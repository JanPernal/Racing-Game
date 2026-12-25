# SHIRANUI E: smooth electric saloon with a glass roof, a light bar at both ends and no grille.
from kit import *
from cabin import *
from rs import tiles, lamp, floor, lining, mirror, tuck
S = Sheet(.004661, 535.25, 418, (.00455, 1308, 420), (.0043, 1308, 907)); WB = 1.46, 1.46; R = .372; TRACK = .797, .797; colour = (.80, .81, .82)
F_ = lambda px, py: ((px - 1308) * .00455, (420 - py) * .00465 - .010); B_ = lambda px, py: ((px - 1308) * .0043, (907 - py) * .0042 - .012); D_ = lambda px, py: ((535.25 - px) * .004661, (418 - py) * .004661) # pixels of the front, rear and side view
def flank(s, y): # a soft haunch over the rear wheels, hollow doors above a line that rises to the rear
    e = .335 + .05 * ss(1.0, -1.0, s); d = y - e; r = np.hypot(s + WB[1], y - R); return .012 * np.exp(-((r - .46) / .13) ** 2) * ss(.30, .55, y) + .024 * np.where(d > 0, np.exp(-(d / .13) ** 2), np.exp(-(d / .20) ** 2)) * ss(1.02, .55, s) * ss(-1.04, -.55, s)
def deck(x, s): return .012 * ss(.34, .60, x) * (1 - ss(.62, .80, x)) * ss(.85, 1.2, s) * ss(2.2, 1.8, s) # shallow folds over the bonnet
body = Body(wbF=WB[0], wbR=WB[1], R=R, arch=.404, yw=.55, up=.55, low=.16, crown=.05, lip=.006, flank=flank, deck=deck, kside=.15, kend=.07,
    bonnet=spl((-2.45, .93), (-2.3, .975), (-2.15, 1.022), (-2.0, 1.045), (-1.7, 1.05), (.8, .975), (1.0, .975), (1.2, .965), (1.5, .938), (1.77, .893), (1.95, .842), (2.14, .762), (2.25, .70), (2.4, .60)),
    wing=spl((-2.45, .88), (-2.25, .945), (-2.0, .995), (-1.6, 1.022), (-1.1, 1.022), (-.3, 1.0), (.4, .982), (.9, .965), (1.2, .945), (1.5, .910), (1.75, .855), (1.95, .785), (2.12, .72), (2.3, .65)), x0=.40, x1=.76,
    wide=spl((-2.4, .84), (-2.05, .885), (-1.75, .912), (-1.35, .926), (-.8, .904), (.0, .900), (.7, .904), (1.1, .915), (1.5, .930), (1.8, .926), (2.05, .905), (2.35, .87)),
    bottom=spl((-2.42, .235), (-2.2, .205), (-1.85, .160), (-1.4, .142), (1.4, .140), (2.0, .150), (2.35, .170)), nose=spl((.12, 2.20), (.20, 2.265), (.32, 2.305), (.40, 2.312), (.49, 2.306), (.60, 2.338), (.67, 2.325), (.75, 2.23), (.9, 1.95)),
    tail=spl((.2, -2.27), (.30, -2.335), (.42, -2.35), (.56, -2.362), (.645, -2.368), (.71, -2.335), (.80, -2.316), (.90, -2.318), (.97, -2.31), (1.05, -2.23)),
    sweepF=spl((0, 0), (.18, .008), (.32, .032), (.46, .070), (.58, .120), (.70, .208), (.79, .305), (.86, .405), (.93, .56)), sweepR=spl((0, 0), (.2, .008), (.36, .030), (.52, .072), (.65, .155), (.73, .245), (.79, .345), (.85, .47), (.92, .66)),
    roof=spl((-2.45, .84), (-2.3, .925), (-2.15, 1.012), (-2.0, 1.090), (-1.85, 1.156), (-1.68, 1.222), (-1.5, 1.287), (-1.3, 1.345), (-1.1, 1.388), (-.9, 1.413), (-.55, 1.434), (-.28, 1.434), (0, 1.410), (.18, 1.376), (.37, 1.320), (.56, 1.245), (.75, 1.156), (.93, 1.058), (1.07, .975), (1.3, .83)),
    cab=spl((-2.4, .47), (-2.1, .555), (-1.7, .655), (-1.25, .735), (-.6, .772), (0, .778), (.6, .768), (1.05, .735)), belt=1.0, lean=.44, lean2=.42, rcrown=.09, cabf=1.18, cabe=-2.5, cabr=spl((.5, -1.8), (.85, -2.05), (.97, -2.20), (1.07, -2.36), (1.2, -2.5), (1.5, -2.6)), kroof=.11, kcab=.07)
box_ = (0, .06, -2.44), (1.05, 1.47, 2.42)
C = Cabin(.355, -.05, .395, -.18, 1.10, 1.05, .60, .895, .735, .975, -1.24, .475, .765, mirror=(0, .085, .42), shelf=(1.0, -1.95))
LIGHT = (.62, .60, .57); T = style(hide=LIGHT, accent=(.50, .485, .46), insert=LEATHER, insertcol=(.50, .485, .46), trim=WOOD, trimcol=(.64, .45, .29), stitch=(.50, .49, .47), dials='big', vents='slats', seat='lounge', gear='', rear=True, toggles=False, screen=(.185, .102), screenpos='top', carpet=(.045, .045, .047), metal=(.48, .48, .50), ambient=(.55, .60, 1.0))
def star(k=1, col=(.05, .05, .055)): a = np.arange(8) * math.pi / 4 + math.pi / 2; P = lambda w: np.stack([np.cos(a), np.sin(a)], 1) * np.where(np.arange(8) % 2, .0085, .036)[:, None] * w * k; return [(P(1), CHROME, (1, 1, 1)), (P(.80), ENAMEL, col)] # four points
def make(lod):
    c = Car(lod); K = Skin(body, (-1.05, *box_[0][1:]), box_[1], (.050, .070, .095)[lod], fine=(.028, .06, .08)[lod]); hi = lod == 0; K.adapt((.0006, .003, .006)[lod], (.017, .04, .065)[lod], (.14, .30, .45)[lod], lambda p: (p[:, 1] > .2) & (np.minimum(np.hypot(p[:, 2] - WB[0], p[:, 1] - R), np.hypot(p[:, 2] + WB[1], p[:, 1] - R)) > .37))
    # windows: the roof is one dark sheet of glass from the windscreen to the tail
    glass = pane(c, K, SIDE, S.side((378, 211, .01), (402, 187, .1), (440, 160, .2), (480, 143, .2), (520, 132, .3), (565, 126.5, .5), (690, 127, .5), (745, 134, .3), (800, 148, .3), (850, 163, .3), (893, 180, .012), (850, 191, .2), (780, 196.5, .5)), rim=.010, frame=.012)
    for P in ((597, 110), (616, 110), (606, 215), (564, 215)), ((753, 110), (760, 110), (757, 215), (749, 215)), ((764, 110), (776, 110), (808, 215), (793, 215)): K.area(SIDE, S.side(*P, r=0), BLACK, on=(glass,))
    pane(c, K, FRONT, outline((-.690, 1.022, .04), (-.540, 1.288, .03), (0, 1.318, .6), (.540, 1.288, .03), (.690, 1.022, .04), (0, 1.008, .6)), rim=.028, frame=.022, where=lambda q: (q[:, 2] > .3) & (q[:, 2] < 1.2))
    up = lambda q: q[:, 1] > 1.04; pane(c, K, TOP, outline((-.535, .335, .03), (0, .355, .8), (.535, .335, .03), (.550, -1.10, .02), (-.550, -1.10, .02)), TINT, rim=.018, frame=.030, where=up); pane(c, K, TOP, outline((-.548, -1.165, .02), (.548, -1.165, .02), (.535, -1.72, .15), (.465, -1.985, .12), (0, -2.02, .8), (-.465, -1.985, .12), (-.535, -1.72, .15)), TINT, rim=.030, frame=.024, where=up)
    K.area(TOP, outline((-.556, -1.09, 0), (.556, -1.09, 0), (.556, -1.175, 0), (-.556, -1.175, 0)), BLACK, where=up)
    # front lamps and the bar of light between them
    hd = View(.45, .10, .9); hl = lamp(K, hd, (FRONT, *F_(1412, 273.5), .004), (FRONT, *F_(1455, 262), .1), (SIDE, *D_(144, 256), .008), (SIDE, *D_(135, 265), .02), (SIDE, *D_(114, 279), .03), (FRONT, *F_(1444, 283), .06), (FRONT, *F_(1412, 281), .004))
    hollow(c, K, hd, hl, -hd.d * .050, BLACK, BLACK, LENS, rim=.005, rimpart=BLACK, face=.05)
    m = F_(1308, 277.3)[1]; K.area(FRONT, outline((-.485, m - .0165, 0), (.485, m - .0165, 0), (.485, m + .0165, 0), (-.485, m + .0165, 0)), BLACK, sink=.003, face=.05, where=lambda q: q[:, 2] > 1.9); K.area(FRONT, outline((-.470, m - .008, 0), (.470, m - .008, 0), (.470, m + .008, 0), (-.470, m + .008, 0)), DRL, on=(BLACK,), face=.05, where=lambda q: q[:, 2] > 1.9)
    if lod < 2:
        q, n = K.trace(FRONT, [F_(x, y) for x, y in ((1415, 277.3), (1428, 279.3), (1444, 280), (1468, 277.5), (1488, 274.2))], -.012); c.tube(q, .0065, DRL, n=6, mirror=True, up=n, flat=.6); q, n = K.trace(FRONT, [F_(1488, 274.2), F_(1494, 268), F_(1496, 256)], -.012); c.tube(q, .0065, DRL, n=6, mirror=True, up=n, flat=.6)
        for x, y in ((1446, 270.5), (1457, 268.5), (1472, 265.5), (1483, 263)): o, n = K.ray(FRONT, *F_(x, y)); d = unit(n * .4 + (0, 0, 1)); tiles(c, [o - n * .020], [d], (.0205, .0135), BOWL); c.disc(o - n * .0175, d, .0105, BULB, seg=14, dome=.005, mirror=True)
        if hi: tiles(c, *K.trace(FRONT, [F_(1449 + i * 7.5, 276.6 - max(0, i - 2) * .95) for i in range(5)], -.010), (.012, .0030), BLINK)
    else: q, n = K.trace(FRONT, [F_(x, y) for x, y in ((1412, 277.3), (1444, 279), (1488, 273))], .003); c.tube(q, .008, DRL, n=4, mirror=True, up=n, flat=.6) # the lamps still shine from afar
    # lower intake with slats, slits at the corners
    it = outline(*[(x * s, y) for s, l in ((1, 1), (-1, -1)) for x, y in ((.55, .322), (.62, .300), (.775, .212))[::l]], r=.015); hollow(c, K, FRONT, it, (0, 0, -.075), PLASTIC, UNDER, face=.05, rim=.008, rimpart=BLACK)
    K.area(FRONT, outline((.822, .53, .012), (.850, .53, .012), (.862, .40, .10), (.853, .275, .012), (.835, .285, .012), (.815, .42, .10)), BLACK, sink=.012, face=.03, fine=.012, where=lambda q: q[:, 2] > 1.7)
    if lod < 2:
        for y, x in ((.235, .72), (.264, .67), (.293, .60)): q, n = K.trace(FRONT, [(x * t, y) for t in np.linspace(-1, 1, 9)], 0); c.tube(q - (0, 0, .018), .0065, BLACK, n=6, up=(0, 1, 0), flat=.5)
    # rear lamps
    tv = View(.6, 0, -.8); back = lambda q: q[:, 2] < -1.75; y0, y1, ym = .822, .886, .857; tl = lamp(K, tv, (BACK, .400, y0, .002), (BACK, .400, y1, .002), (BACK, .70, y1, .02), (SIDE, *D_(988, 228.5), .03), (SIDE, *D_(961, 233), .006), (SIDE, *D_(980, 242), .03), (BACK, .70, y0, .02))
    if lod < 2: hollow(c, K, tv, tl, -tv.d * .040, BLACK, BLACK, LENS, rim=.004, rimpart=BLACK, face=.02, where=back)
    else: K.area(tv, tl, BLACK, face=.02, where=back)
    x = .400 if lod < 2 else .80; K.area(BACK, outline((-.402, y0, 0), (.402, y0, 0), (.402, y1, 0), (-.402, y1, 0)), BLACK, sink=.003, where=back, face=.05); K.area(BACK, outline((-x, ym - .010, 0), (x, ym - .010, 0), (x, ym + .010, 0), (-x, ym + .010, 0)), TAIL, on=(BLACK,), where=back, face=.02)
    if lod < 2:
        lay = lambda view, pts, r, part: (lambda q, m: c.tube(q, r, part, n=6, mirror=True, up=m, flat=.6))(*K.trace(view, pts, -.010)); lay(BACK, [(.402, ym), (.50, ym), (.60, ym), (.70, ym)], .0095, TAIL); lay(SIDE, [(-2.19, ym), (-2.10, ym + .002), (-2.02, ym + .008)], .0085, TAIL)
        if hi: [tiles(c, *K.trace(BACK, [(.425 + i * .0225, y) for i in range(13)], -.010), (.0085, .0050), part) for y, part in ((ym + .019, BRAKE),)]; tiles(c, *K.trace(BACK, [(.425 + i * .0225, ym - .021) for i in range(4)], -.010), (.0085, .0060), REVERSE); tiles(c, *K.trace(BACK, [(.515 + i * .0225, ym - .021) for i in range(9)], -.010), (.0085, .0060), BLINK)
    # everything dark below: splitter, sills, diffuser
    yb = spl((-2.45, .405), (-2.34, .400), (-2.24, .360), (-2.14, .305), (-2.0, .268), (-1.8, .235), (-1.2, .205), (-1.0, .210), (-.86, .245), (-.70, .268), (-.2, .262), (.5, .243), (.8, .225), (1.1, .200), (1.8, .190), (2.4, .200)); K.area(SIDE, lambda p: (p[..., 1] - yb(p[..., 2])) * .9, PLASTIC, face=-2)
    under = lambda p: p[..., 1] - body.bottom(p[..., 2]) - .026; K.cut(under, K.part == PLASTIC); K.part[K.inside(under) & (K.part == PLASTIC)] = UNDER
    if lod < 2:
        bar(c, K, BACK, (.500, .372), (.735, .362), .0095, REDLENS, 6, .001, flat=.35)
        for x in (0, .28, .44): q = K.ray(BACK, x, .29)[0]; c.box((x, .245, q[2] + .012), (.0045, .055, .022), PLASTIC, mirror=x > 0)
        q, n = K.trace(BACK, [(x, .335) for x in np.linspace(-.48, .48, 9)], .001); c.tube(q, .005, BLACK, n=6, up=n, flat=.6); plate(c, .555, K.ray(BACK, 0, .60)[0][2] - .004)
        b, n = K.ray(FRONT, 0, .752); badge(c, b, n, (0, 1, 0), star()); b, n = K.ray(BACK, 0, .752); badge(c, b, n, (0, 1, 0), star(1.15))
    # gaps, flush handles
    if lod < 2:
        g = (.0045, .008)[lod]; K.groove(SIDE, S.side((385, 198, .01), (352, 222, .06), (343, 246, .08), (341, 300, .3), (347, 384, .01), (738, 384, .02), (768, 303, .15), (797, 248, .2), (810, 216, .05), (788, 188, .01), (590, 180, 0)), g)
        sB = lambda y: D_(567, 0)[0] - .085 * ss(.60, 1.01, y) ** 1.6; K.groove(SIDE, lambda p: sB(p[..., 1]) - p[..., 2], g, where=lambda q: (q[:, 1] > .2) & (q[:, 1] < 1.02) & (np.abs(q[:, 2] + .19) < .13))
        K.groove(TOP, outline((-.72, .98, .05), (-.745, 1.40, .3), (-.700, 1.80, .3), (-.52, 2.12, .06), (0, 2.225, 1), (.52, 2.12, .06), (.700, 1.80, .3), (.745, 1.40, .3), (.72, .98, .05)), g, where=lambda q: (q[:, 1] > .6) & (q[:, 2] > .4), face=.1)
        K.groove(BACK, outline((-.64, 1.2, 0), (.64, 1.2, 0), (.625, .80, .1), (.595, .635, .07), (.50, .605, .07), (-.50, .605, .07), (-.595, .635, .07), (-.625, .80, .1)), g, where=lambda q: (q[:, 2] < -2.0) & (q[:, 1] < .985))
        for x, y in ((533, 239.5), (756.5, 233)): q = outline(*[(a * .113, b * .0235, .023) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) + D_(x, y); K.groove(SIDE, q, .0032, .006); w = K.pick(SIDE, q) & K.inside(lambda p: sd(q, SIDE.flat(p)) + .001); v = np.unique(K.T[w]); K.dip[v] = np.maximum(K.dip[v], .0015)
    wells(c, K, body); floor(c, K)
    if lod < 2: lining(c, K, .985, (.58, .57, .54))
    k0 = len(c.P); cabin(c, C, T, K); tuck(c, body, k0)
    for m in c.M: m[m == DIALS + 64] = DIALS2 # a plain display instead of drawn dials
    # front blade, tail spoiler
    xs = np.linspace(-.88, .88, (25, 13, 7)[lod]); f = 2.325 - body.sweepF(np.abs(xs)) * .95; c.loft([[(x, .160, s - .14), (x, .160, s), (x, .168 + .02 * ss(.5, .88, abs(x)), s + .012), (x, .178 + .02 * ss(.5, .88, abs(x)), s), (x, .178, s - .14)] for x, s in zip(xs, f)], BLACK)
    xs = np.linspace(-.67, .67, (25, 13, 7)[lod]); r_ = []
    for x in xs: e = abs(x) / .67; tip = -2.372 + .23 * e ** 2.6; y = 1.018 - .040 * e * e; w = .115 * (1 - .75 * e ** 4); r0, r1 = (min(K.ray(TOP, abs(x), max(tip + w * k, -2.27))[0][1], y) for k in (1, .5)); r_.append([(x, r0 - .015, tip + w), (x, r0 + .003, tip + w * .96), (x, r1 * .5 + y * .5 + .002, tip + w * .5), (x, y, tip + .006), (x, y - .005, tip), (x, y - .013, tip + .008), (x, r1 - .012, tip + w * .5)])
    c.loft(r_, CARBON)
    mirror(c, (.940, 1.050, .600), (.112, .060, .098), (.790, .975, .640), C.eye, PAINT)
    if lod < 2:
        for w in (1, -1): q, n = K.trace(FRONT, [(w * .02 if w > 0 else -.62, 1.000), (w * .32 if w > 0 else -.32, .998), (w * .60 if w > 0 else -.04, 1.018)], .014); c.tube(q, .007, WIPER, n=5)
    lim = (.0004, .0014, .005)[lod], (.16, .35, .55)[lod], (.055, .20, .30)[lod]; [K.thin(*lim) for _ in range(3)]; K.finish(c, *lim); return c
NAME = 'shiranui'
def rim(lod, rear=False): # machined blades with a dark one behind each
    w = .255 if not rear else .262; c = wheel(lod, R, .304, w, 7, False, style=.20, cap=star(.6, (.55, .55, .57)), width=(.030, .085), disc=.180, dark=.8, col=(.66, .66, .68)); X = w / 2 - .026
    for i in range(7):
        q = []
        for t in np.linspace(0, 1, 3 if lod else 6): a = math.pi / 2 + (i + .42) * 2 * math.pi / 7 + .26 * t; r = .050 + .242 * t; b = .012 + .062 * math.sin(math.pi * min(1, .12 + t * .72)); d, u = A(0, math.cos(a), math.sin(a)), A(0, -math.sin(a), math.cos(a)); q.append([A(X - .018, 0, 0) + d * r - u * b, A(X - .012, 0, 0) + d * r, A(X - .022, 0, 0) + d * r + u * b, A(X - .032, 0, 0) + d * r])
        c.loft(q, BLACK)
    return c
def brake(rear=False): return caliper(0, .180, (.12, .12, .125))
