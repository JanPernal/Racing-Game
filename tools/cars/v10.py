# TENRAI V10: mid-engined two-seater with its engine under glass.
from kit import *
from cabin import *
class Drawing(Sheet): # the sheet shows the wheels closer to the ends than 2.60 m between the axles allow, so every stretch has a scale of its own
    def __init__(s): pass
    def s(_, px): return np.interp(px, (0, 297, 982.3, 1200), (2.518, 1.30, -1.30, -2.301))
    def side(S, *P, r=.02): return outline(*[(S.s(q[0]), (315 - q[1]) * .0041, *q[2:]) for q in P], r=r)
    def front(S, *P, r=.02): return outline(*[((1484 - q[0]) * .00385, (316 - q[1]) * .00406, *q[2:]) for q in P], r=r)
    def rear(S, *P, r=.02): return outline(*[((q[0] - 1484) * .00364, (787 - q[1]) * .00375, *q[2:]) for q in P], r=r)
    def top(S, *P, r=.02): return outline(*[((609 - q[1]) * .004, S.s(q[0]), *q[2:]) for q in P], r=r)
S = Drawing(); JAWS = S.front((1284, 229, .012), (1360, 244, .3), (1396, 252, .03), (1414, 271, .02), (1407, 277, .02), (1300, 277, .06), (1271, 266, .05)), S.front((1428, 244, .012), (1540, 244, .012), (1519, 283, .012), (1449, 283, .012)) # the intakes of the nose
WB = 1.30, 1.30; R = .358; TRACK = .80, .805; colour = (.36, .012, .016)
class Hull(Body): # like Body, but with a windscreen bent round the driver, engine bay glass between two buttresses, and sculpted doors
    def __call__(b, p):
        x, y, s = np.abs(p[..., 0]), p[..., 1], p[..., 2]; W = b.wide(s) - np.where(y > b.yw, b.up, b.low) * (y - b.yw) ** 2; wd = np.minimum(np.hypot(s - b.wbF, y - R), np.hypot(s + b.wbR, y - R)); W = W + b.lip * gauss(wd - b.arch - .012, .03) * (y > .2)
        m = ss(-1.0, -.55, s) * (1 - ss(.55, .95, s)); W = W - m * (.050 * gauss(y - .47 + .10 * s, .115) - .012 * gauss(y - .27 + .16 * s, .07)) # hollow flank between the shoulder and a lower crease that climbs towards the rear
        rear = -.47 - .62 * (y - .38); W = W - .075 * (1 - ss(rear + .06, rear + .34, s)) * ss(rear, rear + .05, s) * ss(.30, .42, y) * (1 - ss(.72, .80, y)) # channel that leads the air into the side intake
        t = ss(.42, .74, x); T = b.bonnet(s) * (1 - t) + b.wing(s) * t - .02 * x * x; e = x - .36 - .10 * (1.9 - s); f = ss(1.0, 1.35, s) * (1 - ss(2.0, 2.25, s)); T = T + f * (.012 * gauss(e, .05) - .020 * gauss(e - .13, .09)) # ridge from the lamps to the windscreen with a channel beside it
        d = smax(x - W, (y - T) * .92, .15); n = np.zeros(d.shape); w = (s > 1.8) & (y < .42) & (y > .1)
        if w.any(): q = np.stack([x[w], y[w]], 1); n[w] = .017 * gauss(np.minimum(sd(JAWS[0], q), sd(JAWS[1], q)) - .018, .0145) # painted lips round them
        d = smax(d, b.bottom(s) - y, .04); d = smax(d, smax((s - n - b.nose(y) + b.sweepF(x)) * .75, (b.tail(y) + b.sweepR(x) - s) * .75, .01), .045)
        cw = b.cab(s) - np.where(y > .80, .74 * (y - .80) + .55 * (y - .80) ** 2, np.where(y > .68, .74 * (y - .80), 1.8 * (.68 - y) - .09)); q = s + .50 * x * x * ss(.30, 1.1, s)
        c = smax((x - cw) * .82, (y - b.roof(q) + .13 * x * x) * .85, .10); c = np.maximum(c, np.maximum(s - 1.45, -1.85 - s)); d = smin(d, c, .05)
        g = b.pit(s); return smax(d, -smax(smax(x - b.glass(s), g - y, .02), np.abs(s + 1.0) - .60, .02), .012) # the engine cover lies a little lower than the buttresses beside it
body = Hull(wbF=WB[0], wbR=WB[1], R=R, arch=.392, yw=.62, up=.75, low=.20, lip=.010,
    bonnet=spl((-2.1, .84), (-1.95, .838), (-1.75, .825), (-1.5, .81), (-1.2, .80), (0, .78), (.9, .79), (1.2, .795), (1.37, .782), (1.534, .757), (1.698, .722), (1.862, .672), (2.026, .605), (2.19, .515), (2.30, .447), (2.42, .37)),
    wing=spl((-2.1, .875), (-1.95, .885), (-1.75, .905), (-1.5, .925), (-1.3, .930), (-1.1, .915), (-.85, .885), (-.6, .850), (-.3, .815), (.1, .790), (.6, .775), (.95, .780), (1.15, .797), (1.32, .800), (1.5, .775), (1.7, .715), (1.862, .650), (2.026, .575), (2.19, .49), (2.42, .37)),
    wide=spl((-2.1, .955), (-1.7, .967), (-1.4, .975), (-1.15, .973), (-.9, .955), (-.65, .930), (-.3, .918), (.4, .914), (.8, .920), (1.1, .940), (1.35, .948), (1.7, .945), (2.4, .93)),
    bottom=spl((-2.1, .23), (-1.95, .19), (-1.7, .135), (-1.3, .11), (1.3, .10), (2.4, .105)), nose=spl((.05, 2.30), (.15, 2.30), (.26, 2.295), (.34, 2.345), (.40, 2.385), (.46, 2.39), (.6, 2.40)),
    tail=spl((.10, -1.94), (.25, -2.02), (.40, -2.045), (.56, -2.065), (.62, -2.055), (.69, -2.01), (.755, -1.995), (.81, -2.04), (.85, -2.055), (.95, -2.04)),
    sweepF=spl((0, 0), (.2, .020), (.32, .05), (.436, .107), (.616, .190), (.728, .272), (.804, .355), (.876, .50), (.95, .70)), sweepR=spl((0, 0), (.2, .006), (.41, .04), (.584, .075), (.70, .12), (.784, .18), (.844, .25), (.924, .42), (.97, .62)),
    roof=spl((-1.85, .74), (-1.65, .80), (-1.5, .835), (-1.25, .892), (-.987, .955), (-.76, 1.015), (-.456, 1.082), (-.217, 1.128), (0, 1.150), (.15, 1.157), (.31, 1.147), (.43, 1.121), (.58, 1.064), (.833, .955), (1.18, .80), (1.45, .68)),
    cab=spl((-1.85, .33), (-1.5, .41), (-1.2, .52), (-.95, .625), (-.6, .735), (-.2, .792), (.2, .805), (.6, .797), (.9, .775), (1.3, .72)),
    pit=spl((-1.62, .800), (-1.45, .836), (-1.25, .880), (-.987, .940), (-.76, .997), (-.52, 1.055), (-.44, 1.10), (-.38, 1.14)), glass=spl((-1.62, .16), (-1.50, .27), (-1.35, .345), (-.98, .45), (-.70, .525), (-.55, .515), (-.40, .45)))
box_ = (0, .04, -2.2), (1.04, 1.22, 2.5)
C = Cabin(.35, -.20, .25, -.33, .90, .87, .43, .765, .69, .80, -.62, .315, .64, .135); T = style(dials='big', stitch=(.55, .03, .03), accent=(.50, .015, .015), seat='bucket', gear='knob')
def shield(k=1): # yellow shield with a black cross whose arms widen outwards
    o = A((-.026, .024), (-.018, .031), (-.009, .027), (0, .033), (.009, .027), (.018, .031), (.026, .024), (.027, .004), (.018, -.020), (0, -.036), (-.018, -.020), (-.027, .004))[::-1] * k; x = A((-.0025, .0025), (-.0045, .019), (.0045, .019), (.0025, .0025), (.016, .0045), (.016, -.0045), (.0025, -.0025), (.0045, -.022), (-.0045, -.022), (-.0025, -.0025), (-.016, -.0045), (-.016, .0045))[::-1] * k
    return [(o, ENAMEL, (.30, .30, .28)), (o * .92, ENAMEL, (.90, .62, .01)), (x + (0, .001), ENAMEL, (.012, .012, .012))]
def slab(c, K, view, rows, off, part, d=None): # panel standing `off` in front of the body, on both sides: rows of points of a view, with an edge round it that goes back to the body
    P, N = zip(*[K.trace(view, r) for r in rows]); P, N = np.array(P), np.array(N); m, n = P.shape[:2]; d = unit(view.d if d is None else A(*d)); q = (P + d * off).reshape(-1, 3); T = np.array([t for i in range(m - 1) for a in range(i * n, i * n + n - 1) for t in ((a, a + 1, a + n + 1), (a, a + n + 1, a + n))])
    if (np.cross(q[T[:, 1]] - q[T[:, 0]], q[T[:, 2]] - q[T[:, 0]]) @ d).sum() < 0: T = T[:, ::-1]
    c.add(q, N.reshape(-1, 3), T, part, mirror=True); e = rim_edges(T); b = q - d * (off + .02); c.flatfaces(np.vstack([q, b]), [(i, i + len(q), j + len(q), j) for i, j in e], part, mirror=True)
def engine(c): # two red cylinder heads with their intake runners in a dark bay
    f = .52; c.box((0, f, -1.10), (.56, .01, .46), UNDER, (.05, .05, .05))
    for z in (-.655, -1.56): c.box((0, .66, z), (.56, .15, .01), UNDER, (.05, .05, .05))
    c.box((.56, .66, -1.10), (.01, .15, .46), UNDER, (.05, .05, .05), mirror=True); c.box((0, .62, -1.02), (.30, .10, .30), PLASTIC, r=.03); c.box((.175, .795, -.90), (.058, .040, .175), ENAMEL, (.42, .015, .02), r=.018, mirror=True)
    if c.lod: return
    c.box((.175, .836, -.90), (.036, .003, .150), ENAMEL, (.30, .010, .015), r=.002, mirror=True); c.box((0, .74, -.92), (.050, .030, .20), CARBON, r=.012)
    for k in range(5): # runners to the middle and to the outside
        z = -.76 - k * .066; c.tube([(.118, .800, z), (.085, .822, z - .010), (.055, .800, z - .022), (.040, .755, z - .030)], .015, CHROME, n=6, mirror=True); c.tube([(.232, .795, z), (.268, .800, z - .008), (.292, .765, z - .016), (.300, .70, z - .020)], .014, CHROME, n=6, mirror=True)
        c.lathe([(0, .008), (.006, .008), (.008, .004), (.008, .0001)], 8, CHROME, at=(.175, .838, z), axis=(0, 1, 0), mirror=True)
    for z, w in ((-.700, .030), (-1.105, .034)): c.lathe([(-w, .044), (-w * .7, .050), (w * .7, .050), (w, .044)], 18, CHROME, at=(.175, .790, z), axis=(0, 0, 1), mirror=True)
    c.tube([(.175, .790, -1.13), (.175, .785, -1.21), (.13, .765, -1.29), (0, .755, -1.33)], .044, PLASTIC, n=12, mirror=True); c.lathe([(0, .050), (.020, .050), (.028, .040), (.030, .0001)], 20, BRUSHED, (.6, .6, .6), (0, .745, -1.17), (0, 1, 0)); c.lathe([(0, .026), (.030, .026), (.034, .020), (.034, .0001)], 14, ENAMEL, (.55, .02, .02), (.30, .69, -1.28), (0, 1, 0))
    c.tube([(-.50, .80, -1.30), (-.10, .80, -1.38), (.10, .80, -1.38), (.50, .80, -1.30)], .014, CARBON, n=8); c.tube([(.44, .60, -.70), (.44, .66, -.95), (.40, .62, -1.30)], .020, PLASTIC, n=8, mirror=True)
def lighter(c, tol, bend): # thins out the seats, the padding, the lining and the mirrors, which come finer than anyone will ever see them
    n = 0
    for i, t in enumerate(c.T):
        if len(t) > 700 and c.M[i].max() < 100: K = Skin.__new__(Skin); K.P, K.N, K.T, K.part, K.col, K.dip = c.P[i], c.N[i], t - n, np.array(c.M[i]), np.array(c.C[i]), np.zeros(len(c.P[i])); K.thin(tol, .35, bend); c.T[i], c.M[i], c.C[i] = K.T + n, K.part, K.col
        n += len(c.P[i])
def make(lod):
    c = Car(lod); pane_ = GLASS if lod < 2 else TINT # from afar the windows are dark, as there is no cabin behind them
    K = Skin(body, (-1.05, *box_[0][1:]), box_[1], (.054, .072, .125)[lod], fine=(.032, .06, .15)[lod]); hi = lod == 0; K.adapt((.0010, .0035, .014)[lod], (.018, .04, .11)[lod], (.18, .30, .6)[lod], lambda p: (p[:, 1] > .10) & (np.minimum(np.hypot(p[:, 2] - WB[0], p[:, 1] - R), np.hypot(p[:, 2] + WB[1], p[:, 1] - R)) > .35))
    # glass: windscreen, black pillars and side windows read as one visor
    cowl = S.top((260, 609, .3), (268, 530, .3), (300, 468, .2), (360, 424, .1), (403, 412, .03), (553, 450, .04), (536, 520, .4), (531, 609, 0), (531, 640, 0), (260, 640, 0)); K.area(TOP, cowl, BLACK, where=lambda q: q[:, 1] > .68, face=.12)
    pane(c, K, TOP, S.top((322, 609, .3), (337, 516, .3), (372, 446, .1), (392, 430, .02), (524, 466, .04), (516, 540, .3), (512, 609, 0), (512, 640, 0), (322, 640, 0)), pane_, rim=.003, where=lambda q: q[:, 1] > .70, face=.12, deep=.045)
    dlo = S.side((418, 123, .02), (452, 106, .1), (487, 86, .2), (523, 65, .2), (560, 55, .2), (610, 51, .4), (655, 54, .3), (702, 63, .3), (752, 74, .3), (789, 85, .01), (750, 96, .2), (697, 108, .3), (640, 116, .4), (560, 121, .4), (470, 124, .3)); pil = lambda p: S.s(697) - .012 - .10 * (p[..., 1] - .95) - p[..., 2]
    glass = pane(c, K, SIDE, dlo, pane_, rim=.012, frame=.012, face=.12, deep=.045); K.cut(lambda p: -pil(p), K.part == glass); K.part[(K.part == glass) & K.inside(lambda p: -pil(p))] = CARBON if hi else BLACK # the corner behind the door is closed
    # engine cover: black frame, mesh beside it
    where = lambda q: (q[:, 2] < -.3) & (q[:, 1] > .7); K.area(TOP, S.top((760, 640, 0), (760, 492, .10), (790, 476, .10), (825, 476, .10), (913, 500, .3), (993, 523, .12), (1022, 548, .08), (1028, 609, 0), (1028, 640, 0)), BLACK, where=where, sink=.004)
    if lod < 2: K.area(TOP, S.top((772, 493, .01), (795, 482, .06), (828, 481, .08), (900, 500, .05), (928, 512, .02), (905, 512, .02)), HONEY, on=(BLACK,), where=where, sink=.010)
    pane(c, K, TOP, S.top((778, 640, 0), (778, 514, .04), (850, 519, .3), (988, 540, .06), (1002, 565, .06), (1003, 609, 0), (1003, 640, 0)), pane_, rim=.004, where=where, deep=.02)
    if lod < 2: engine(c)
    # headlamps: a black housing under a clear cover, two projectors and a light line round the outer and lower edge
    P = [(1251, 155, .01), (1265, 156, .03), (1300, 172, .3), (1340, 193, .1), (1351, 206, .006), (1344, 209, .01), (1300, 202, .15), (1270, 190, .1), (1257, 172, .1)]; nose = lambda q: q[:, 2] > 1.4; at = lambda x, y: ((1484 - x) * .00385, (316 - y) * .00406)
    if lod == 2: K.area(FRONT, S.front(*P), LENS, rim=.012, rimpart=BLACK, where=nose, face=.08); K.area(FRONT, S.front((1259, 160, 0), (1266, 160, 0), (1278, 186, 0), (1300, 196, 0), (1342, 203, 0), (1342, 208, 0), (1300, 202, 0), (1270, 190, 0)), DRL, on=(LENS, BLACK), where=nose, face=.08)
    else: hollow(c, K, FRONT, S.front(*P), (0, -.012, -.055), BLACK, BLACK, LENS, rim=.005, rimpart=BLACK, where=nose, face=.08)
    if lod < 2:
        q, n = K.trace(FRONT, [at(*v) for v in ((1264, 159), (1267, 170), (1273, 181), (1283, 190.5), (1300, 197.5), (1322, 202.5), (1341, 205.5))], -.016); c.tube(q, .0055, DRL, n=6, mirror=True, up=n, flat=1.3); q, n = K.trace(FRONT, [at(*v) for v in ((1297, 173.5), (1300, 183), (1306, 196))], -.020); c.tube(q, .0035, DRL, n=5, mirror=True, up=n)
        for u, v, r in ((1284, 175.5, .024), (1312, 187.5, .021), (1328, 196.5, .013)): p, n = K.ray(FRONT, *at(u, v)); ax = unit(n * (1, .35, 1) + (0, 0, 1.6)); p = p - ax * .052; c.lathe([(0, r * .75), (.018, r), (.024, r * .98), (.022, r * .84), (.006, r * .5)], 16, BOWL, at=p, axis=ax, mirror=True); c.disc(p + ax * .008, ax, r * .72, BULB, seg=14, dome=r * .3, mirror=True)
    # front end: three intakes under the beak, slots at the corners, carbon blade
    hollow(c, K, FRONT, JAWS[0], (0, -.01, -.16), PAINT, HONEY, face=.1, wallcol=(1, 1, 1)); hollow(c, K, FRONT, JAWS[1], (0, 0, -.12), PLASTIC, HONEY, face=.1)
    hollow(c, K, FRONT, S.front((1244, 202, .004), (1254, 218, .03), (1255, 240, .03), (1249, 264, .004), (1248, 234, .05)), (-.03, 0, -.05), PLASTIC, UNDER, face=.02, where=lambda q: q[:, 2] > 1.6)
    if lod < 2:
        for u in (-.055, .055): c.box((u, .205, 2.29), (.004, .075, .03), PLASTIC)
        bar(c, K, FRONT, at(1277, 262), at(1405, 270), .008, PLASTIC, 7, -.03, flat=.6)
    lip = np.array([A(x, .135, body.nose(.13) - .012 - body.sweepF(x)) for x in np.linspace(0, .84, (14, 8, 5)[lod])] + [K.ray(SIDE, s, .135)[0] for s in (1.85, 1.715)]); tan = unit(np.gradient(lip * (1, 0, 1), axis=0)); out = np.cross(tan, A(0, 1, 0)); out = out * np.sign((out * A(.6, 0, 1)).sum(1))[:, None]; w = np.interp(np.arange(len(lip)), (0, 3, len(lip) - 4, len(lip) - 1), (.030, .040, .045, .015))[:, None]; h = np.interp(lip[:, 0], (0, .2, .32, 1), (.088, .088, .078, .078))[:, None] * A(0, 1, 0); q = lip * (1, 0, 1) + h
    c.loft(np.stack([q - out * .10, q + out * w, q + out * (w + .004) + (0, .008, 0), q + out * w + (0, .016, 0), q - out * .10 + (0, .030, 0)], 1), CARBON, mirror=True)
    # rear end: lamps in a hollow band, exhausts in the middle, diffuser in two halves
    tl = S.rear((1588, 597, .01), (1618, 587, .04), (1650, 584, .05), (1696, 585, .04), (1717, 592, .03), (1724, 602, .02), (1719, 614, .02), (1704, 621, .03), (1630, 621, .04), (1608, 616, .03)); lamp = lambda q: q[:, 2] < -1.4; K.area(BACK, tl, BLACK, rim=.006, rimpart=BLACK, sink=.022, where=lamp, face=.05); K.area(BACK, S.rear((1594, 595.5, .003), (1713, 595.5, .003), (1713, 601.5, .003), (1594, 601.5, .003)), TAIL, on=(BLACK,), where=lamp, face=.05)
    if lod < 2:
        K.area(BACK, S.rear((1668, 606, .003), (1674, 613, .004), (1703, 613, .004), (1709, 606, .003), (1713, 606, .003), (1706, 617, .008), (1672, 617, .008), (1663, 606, .003)), BRAKE, on=(BLACK,), where=lamp, face=.05); K.area(BACK, S.rear((1672, 588, .003), (1700, 588.5, .003), (1706, 592, .003), (1668, 592, .003)), BLINK, on=(BLACK,), where=lamp, face=.05)
        K.area(BACK, S.rear((1614, 606, .003), (1652, 606, .003), (1656, 612, .003), (1620, 612, .003)), REVERSE, on=(BLACK,), where=lamp, face=.05)
    hollow(c, K, BACK, S.rear((1440, 640, 0), (1526, 638, .03), (1552, 662, .03), (1688, 676, .06), (1703, 692, .05), (1734, 744, .01), (1690, 760, 0), (1440, 760, 0)), (0, 0, .10), PLASTIC, HONEY, where=lambda q: q[:, 2] < -1.6, face=-.2)
    if lod < 2:
        q = .093, .447; c.lathe([(-.16, .058), (.020, .060), (.028, .064), (.027, .070), (.018, .073), (-.16, .073)], 36, CHROME, at=(*q, -2.02), axis=(0, 0, -1), mirror=True); c.disc((*q, -1.95), (0, 0, -1), .060, UNDER, (0, 0, 0), 24, mirror=True); c.lathe([(-.10, .088), (.0, .086), (.004, .080), (-.03, .076)], 28, CARBON, at=(*q, -2.02), axis=(0, 0, -1), mirror=True)
    r = lambda *v: [((x - 1484) * .00364, (787 - y) * .00375) for x, y in v]; e = np.linspace(0, 1, (9, 5, 4)[lod])
    top = np.array(r(*[(np.interp(k, (0, .1, .8, 1), (1537, 1550, 1676, 1696)), np.interp(k, (0, .1, .8, 1), (692, 684, 689, 706))) for k in e])); low_ = np.array(r(*[(np.interp(k, (0, 1), (1523, 1712)), np.interp(k, (0, 1), (752, 748))) for k in e])); slab(c, K, BACK, [top * (1 - k) + low_ * k for k in ((0, .5, 1) if lod < 2 else (0, 1))], .012, CARBON)
    if lod < 2:
        for a, b in (((1578, 696), (1576, 767)), ((1631, 697), (1629, 765)), ((1684, 704), (1690, 758))): # fins
            a, b = r(a, b); a, b = K.ray(BACK, *a)[0], K.ray(BACK, b[0], .13)[0] * (1, 0, 1) + (0, b[1], 0); u = unit(a - b); o = unit(A(0, 0, -1) + u * u[2]); c.box((a + b) / 2 + o * .030, (.004, np.linalg.norm(a - b) / 2, .046), CARBON, axes=[np.cross(u, o), u, o], mirror=True)
        q, n = K.trace(BACK, r((1613, 673), (1645, 675), (1677, 678)), -.02); c.tube(q, .010, REDLENS, n=6, mirror=True, up=n, flat=.8); plate(c, .262, -2.040); c.box((0, .262, -1.95), (.190, .104, .066), CARBON, r=.012)
    # sides: air intake, carbon sill with its blade
    P = S.side((803, 122, .02), (838, 121, .010), (841, 128, .02), (826, 158, .3), (795, 192, .3), (761, 223, .012), (752, 212, .02), (762, 186, .1), (786, 145, .10)); hollow(c, K, SIDE, P, (-.14, 0, -.03), PLASTIC, HONEY if lod == 2 else None, face=-1.1, where=lambda q: (q[:, 2] < -.25) & (q[:, 2] > -.95))
    if lod < 2: a, b = P.min(0) - .02, P.max(0) + .02; c.add([(.81, a[1], a[0]), (.81, a[1], b[0]), (.81, b[1], b[0]), (.81, b[1], a[0])], [(1, 0, 0)] * 4, [(0, 2, 1), (0, 3, 2)], HONEY, uv=[(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])], mirror=True)
    sk = S.side((392, 283, 0), (450, 279, .1), (580, 275, .3), (740, 270, .2), (800, 276, .1), (850, 285, .05), (905, 286, 0), (905, 310, 0), (392, 310, 0)); K.area(SIDE, sk, CARBON, face=-.5, where=lambda q: (np.abs(q[:, 2]) < .93) & (q[:, 1] < .3))
    s_ = np.linspace(.90, -.86, (14, 7, 3)[lod]); e = K.trace(SIDE, np.stack([s_, s_ * 0 + .14], 1))[0][:, 0]; w = np.interp(s_, (-.86, -.7, .8, .90), (.012, .030, .034, .012)); v = lambda dx, y: np.stack([dx, s_ * 0 + y, s_], 1); c.loft(np.stack([v(e - .06, .080), v(e + w, .084), v(e + w + .003, .090), v(e + w, .096), v(e - .06, .112)], 1), CARBON, mirror=True)
    # gaps, handles
    if lod < 2:
        g = (.0045, .008)[lod]; K.groove(SIDE, S.side((433, 119, 0), (414, 140, .06), (410, 178, .3), (416, 232, .3), (424, 268, .05), (442, 274, .05), (600, 270, .5), (664, 261, .15), (690, 246, .2), (708, 212, .4), (724, 168, .3), (731, 134, .04), (700, 104, 0), (640, 112, 0), (560, 117, 0)), g, where=lambda q: q[:, 1] < .815)
        K.groove(TOP, outline((-.2, 2.185, 0), (.40, 2.165, .10), (.47, 2.09, .04), (.455, 1.97, .05), (.60, 1.50, .4), (.735, 1.05, .05), (.70, .95, 0), (-.2, .95, 0)), g, where=lambda q: q[:, 2] > 1.0)
        K.groove(TOP, lambda p: p[..., 2] - S.s(692), g, where=lambda q: q[:, 1] > .97)
        K.groove(TOP, outline((-.2, -1.735, 0), (.30, -1.725, .3), (.56, -1.64, .3), (.80, -1.47, 0), (1.3, -1.0, 0), (1.3, 0, 0), (-.2, 0, 0)), g, where=lambda q: (q[:, 2] < -1.45) & (q[:, 1] > .75))
        K.groove(BACK, S.rear((1440, 590, 0), (1575, 590, .015), (1590, 612, .02), (1570, 619, .03), (1440, 620, 0)), g, where=lambda q: q[:, 2] < -1.8, face=.05)
        if hi: K.groove(SIDE, S.side((678, 145, .012), (712, 143, .012), (715, 146, .012), (710, 153, .012), (680, 156, .012), (675, 153, .012)), .004, .010); K.groove(TOP, oval((.845, -1.02), .055, .060), .004, .005, where=lambda q: (q[:, 1] > .6) & (q[:, 0] > 0), face=.1)
        K.area(SIDE, S.side((1071, 176, .01), (1077, 176, .01), (1083, 197, .01), (1077, 197, .01)), REDLENS, rim=.003, rimpart=BLACK, face=.1)
    low = lambda p: p[..., 1] - .135; K.cut(low, np.abs(K.mids()[:, 2]) > 1.6); K.part[K.inside(low) & (np.abs(K.mids()[:, 2]) > 1.6) & (K.part == PAINT)] = PLASTIC; K.part[(K.norms()[:, 1] < -.6) & (K.mids()[:, 1] < .24) & np.isin(K.part, (PAINT, PLASTIC))] = UNDER
    wells(c, K, body)
    if lod < 2: shell(c, K, .80)
    cabin(c, C, T, K)
    for p, m in zip(c.P, c.M): # the belts hang from the pillar, which leans in more than the common cabin expects
        if (m == BELT + 64).all(): p[:, 0] = np.sign(p[:, 0]) * np.minimum(np.abs(p[:, 0]), .715 - 1.0 * np.maximum(p[:, 1] - .78, 0))
    if lod < 2: q, n = K.trace(TOP, S.top((388, 417, 0), (420, 429, 0), (455, 440, 0), (487, 450, 0), (523, 465, 0), (560, 481, 0), (610, 487, 0), (655, 486, 0), (702, 480, 0), (752, 475, 0)), -.026); c.inside = True; c.tube(q, [.030, .030, .028, .024, .021, .028, .034, .034, .034, .034], HEAD, (.1, .1, .11), n=8, mirror=True, up=n, flat=.45); c.inside = False # lining of the pillar beside the windscreen and of the rail over the door
    if hi: details(c)
    door_mirror(c, (.955, .850, .625), (.104, .047, .088), (.875, .725, .665), C.eye)
    lighter(c, (.0020, .006, .01)[lod], (.40, .60, .9)[lod])
    if lod < 2:
        for a, b in ((-.02, -.60), (.60, .06)): q, n = K.trace(TOP, [(a + (b - a) * k, S.s(300) + .02 - .42 * (a + (b - a) * k) ** 2 - .10 * k) for k in np.linspace(0, 1, 6)], .014); c.tube(q, .007, WIPER, n=5)
        b, n = K.ray(FRONT, 0, .435); badge(c, b, n, (0, 1, 0), shield(1.15)); b, n = K.ray(BACK, 0, .668); badge(c, b, n, (0, 1, 0), shield(1.5))
        for sg in (1, -1): b, n = K.ray(SIDE, .935, .655, sg); badge(c, b, n, (0, 1, 0), shield(1.55))
    K.finish(c, (.0010, .0046, .032)[lod], (.30, .55, 1.4)[lod], (.15, .38, .85)[lod]); return c
def details(c): # what the sports cabin has beyond the common one: three knobs in the console, straps to shut the doors, a strut behind the seats
    c.inside = True; h = C.hipY - .05
    for k in range(3): c.lathe([(0, .025), (.004, .026), (.010, .021), (.020, .019), (.022, .016), (.022, .0001)], 24, BRUSHED if k != 1 else ENAMEL, T.metal if k != 1 else (.45, .02, .02), (0, h + .005, .40 - k * .062), (0, 1, 0))
    c.tube([(-.66, .70, -.60), (-.30, .74, -.60), (.30, .74, -.60), (.66, .70, -.60)], .016, CARBON, n=10); c.inside = False
NAME = 'tenrai'
def rim(lod, rear=False): return wheel(lod, R, .288, .250 if not rear else .300, 5, True, cap=shield(.75), split=.175, width=(.026, .017), disc=.190, dish=.028, col=(.40, .40, .42))
def brake(rear=False): return caliper(0, .190)
