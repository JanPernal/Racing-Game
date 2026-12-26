# SHIROGANE ("silver"): a stately four-door saloon with a wide grille, a crease through the door handles and lamps that lean into the corners.
from kit import *
from cabin import *
from rs import tiles, comb, lamp, floor, lining, mirror, tuck
WB = 1.4695, 1.4695; R = .340; TRACK = .8025, .8095; colour = (.80, .80, .78)
def flank(s, y): # the crease at the height of the handles, hollow doors above a line that rises to the rear, full arches
    k = .895 + .012 * ss(1.4, -1.2, s); c = .007 * np.where(y > k, np.exp(-((y - k) / .045) ** 2), np.exp(-((y - k) / .016) ** 2)) * ss(1.45, .9, s) * ss(-2.15, -1.7, s)
    e = .40 + .05 * ss(1.0, -1.0, s); d = y - e; f, r = np.hypot(s - WB[0], y - R), np.hypot(s + WB[1], y - R)
    return c + .014 * np.exp(-((f - .44) / .11) ** 2) * ss(.25, .5, y) * ss(1.0, .75, y) + .016 * np.exp(-((r - .44) / .12) ** 2) * ss(.25, .5, y) * ss(1.0, .75, y) + .016 * np.where(d > 0, np.exp(-(d / .13) ** 2), np.exp(-(d / .16) ** 2)) * ss(1.0, .6, s) * ss(-1.0, -.6, s)
def deck(x, s): a = .30 + .16 * ss(2.1, .9, s); return .009 * ss(a - .09, a + .02, x) * (1 - ss(a + .02, a + .22, x)) * ss(.85, 1.15, s) * ss(2.18, 1.9, s) # two ridges along the bonnet
corner = spl((0, 0), (.45, .010), (.60, .035), (.72, .07), (.82, .13), (.88, .17), (.93, .17))
body = Body(wbF=WB[0], wbR=WB[1], R=R, arch=.372, yw=.60, up=.42, low=.22, crown=.05, lip=.003, flank=flank, deck=deck, kside=.12, kend=.06,
    bonnet=spl((-2.6, 1.03), (-2.4, 1.055), (-2.19, 1.071), (-2.0, 1.078), (-1.7, 1.06), (.6, 1.035), (.89, 1.030), (1.267, 1.000), (1.55, .968), (1.80, .925), (2.0, .872), (2.12, .825), (2.22, .765), (2.32, .70)),
    wing=spl((-2.6, .96), (-2.4, .995), (-2.15, 1.010), (-1.8, 1.020), (-1.2, 1.025), (-.3, 1.010), (.5, 1.000), (.9, .985), (1.2, .952), (1.5, .910), (1.75, .866), (1.95, .825), (2.12, .765), (2.3, .69)), x0=.42, x1=.76,
    wide=spl((-2.6, .86), (-2.2, .905), (-1.75, .917), (-1.45, .918), (-.8, .910), (0, .908), (.8, .910), (1.45, .917), (1.8, .912), (2.1, .895), (2.35, .86)),
    bottom=spl((-2.62, .34), (-2.27, .285), (-1.95, .235), (-1.6, .200), (1.4, .195), (1.85, .210), (2.1, .250), (2.3, .262)), nose=spl((.12, 2.22), (.20, 2.30), (.27, 2.308), (.38, 2.285), (.47, 2.290), (.56, 2.306), (.65, 2.300), (.74, 2.272), (.82, 2.20), (.95, 1.95)),
    tail=spl((.2, -2.44), (.285, -2.555), (.40, -2.598), (.515, -2.603), (.60, -2.575), (.744, -2.525), (.88, -2.478), (.97, -2.448), (1.03, -2.425), (1.10, -2.35)),
    sweepF=spl((0, 0), (.20, .010), (.36, .045), (.46, .105), (.60, .205), (.72, .310), (.80, .405), (.87, .53), (.93, .70)), sweepR=spl((0, 0), (.25, .010), (.45, .035), (.60, .070), (.72, .115), (.82, .180), (.88, .27), (.93, .45)),
    roof=spl((-2.4, .93), (-2.2, 1.010), (-2.005, 1.098), (-1.86, 1.165), (-1.693, 1.243), (-1.484, 1.338), (-1.276, 1.408), (-.943, 1.455), (-.609, 1.468), (-.276, 1.461), (-.026, 1.436), (.183, 1.388), (.433, 1.292), (.641, 1.165), (.82, 1.042), (1.05, .885)),
    cab=spl((-2.3, .66), (-2.0, .725), (-1.6, .775), (-1.0, .800), (-.3, .805), (.4, .80), (.95, .775)), belt=1.0, lean=.42, lean2=.35, rcrown=.10, cabf=1.02, cabe=-2.22, kroof=.08, kcab=.07,
    extra=lambda d, q: np.maximum(smax(d, (body.tail(q[..., 1]) + corner(q[..., 0]) * ss(.70, .93, q[..., 1]) + body.sweepR(q[..., 0]) - q[..., 2]) * .8, .05), body.bottom(q[..., 2]) - q[..., 1])) # the corners at the back draw in towards the top
box_ = (0, .08, -2.70), (1.05, 1.51, 2.42)
C = Cabin(.365, -.08, .425, -.21, 1.130, .98, .555, .935, .745, .995, -1.26, .440, .795, mirror=(0, .085, .40), shelf=(1.03, -1.95))
T = style(hide=(.075, .072, .070), accent=(.32, .24, .17), insert=LEATHER, insertcol=(.085, .081, .078), trim=WOOD, trimcol=(.42, .30, .21), stitch=(.30, .28, .26), dials='big', vents='round', seat='lounge', gear='', rear=True, toggles=False, screen=(.150, .064), screenpos='top', carpet=(.03, .03, .032), metal=(.58, .58, .60), ambient=(.95, .62, .30))
def crest(k=1, col=(.035, .045, .065)): # a plate with cut corners and three upright strokes of silver, the middle one tallest
    h = lambda w, y, e: A((-w, -y), (w, -y), (w, y - e), (w - e, y), (-w + e, y), (-w, y - e)) * k; b = lambda x, y0, y1: A((x - .0042, y0), (x + .0042, y0), (x + .0042, y1), (x - .0042, y1)) * k
    return [(h(.030, .040, .011), CHROME, (1, 1, 1)), (h(.0255, .0355, .0095), ENAMEL, col), (b(-.0145, -.027, .008), CHROME, (1, 1, 1)), (b(0, -.027, .027), CHROME, (1, 1, 1)), (b(.0145, -.027, .008), CHROME, (1, 1, 1))]
def make(lod):
    c = Car(lod); K = Skin(body, (-1.05, *box_[0][1:]), box_[1], (.050, .070, .095)[lod], fine=(.028, .06, .08)[lod]); hi = lod == 0; K.adapt((.0006, .003, .006)[lod], (.017, .04, .065)[lod], (.14, .30, .45)[lod], lambda p: (p[:, 1] > .2) & (np.minimum(np.hypot(p[:, 2] - WB[0], p[:, 1] - R), np.hypot(p[:, 2] + WB[1], p[:, 1] - R)) > .35))
    # windows: one dark band along the side with the pillars behind it
    band = outline((.735, 1.012, .012), (.705, 1.030, .02), (.555, 1.130, .1), (.393, 1.225, .2), (.187, 1.322, .2), (-.10, 1.390, .3), (-.427, 1.412, .4), (-.744, 1.400, .3), (-1.039, 1.350, .2), (-1.253, 1.268, .12), (-1.400, 1.155, .10), (-1.478, 1.062, .035), (-1.474, 1.040, .012), (-.60, 1.032, .5))
    glass = pane(c, K, SIDE, band, rim=.018, frame=.010, framepart=CHROME)
    for P in ((-.352, 1.45), (-.505, 1.45), (-.483, 1.0), (-.262, 1.0)), ((-1.066, 1.45), (-1.104, 1.45), (-1.082, 1.0), (-1.040, 1.0)): K.area(SIDE, outline(*[(*q, 0) for q in P]), BLACK, on=(glass,))
    pane(c, K, FRONT, outline((-.722, 1.020, .04), (-.585, 1.350, .05), (0, 1.385, .7), (.585, 1.350, .05), (.722, 1.020, .04), (0, 1.030, .6)), rim=.026, frame=.006, where=lambda q: (q[:, 2] > .05) & (q[:, 2] < 1.1))
    pane(c, K, BACK, outline((-.645, 1.125, .05), (-.505, 1.355, .07), (0, 1.388, .7), (.505, 1.355, .07), (.645, 1.125, .05), (0, 1.112, .6)), TINT, rim=.030, frame=.006, where=lambda q: (q[:, 2] < -1.2) & (q[:, 1] > 1.07), face=.05)
    # front lamps: two curved brows of light over a projector
    hd = View(.45, .10, .9); hl = lamp(K, hd, (FRONT, .523, .752, .03), (FRONT, .704, .787, .05), (SIDE, 1.833, .770, .008), (SIDE, 1.855, .724, .03), (SIDE, 1.95, .668, .06), (FRONT, .650, .612, .04), (FRONT, .560, .603, .03), (FRONT, .461, .600, .010), (FRONT, .474, .650, .03))
    hollow(c, K, hd, hl, -hd.d * .055, BLACK, BLACK, LENS, rim=.005, rimpart=BLACK, face=.05)
    brow = ((.782, .762), (.750, .720), (.716, .686), (.668, .660)), ((.722, .772), (.678, .742), (.642, .702), (.618, .655), (.560, .634))
    if lod < 2:
        for k, L in enumerate(brow): u = np.linspace(0, 1, len(L)); fx, fy = (spl(*zip(u, [a[i] for a in L])) for i in (0, 1)); L = [(float(fx(t)), float(fy(t))) for t in np.linspace(0, 1, 13)]; q, n = K.trace(FRONT, L, -.014); c.tube(q, .0068, DRL, n=6, mirror=True, up=n, flat=.6)
        o, n = K.ray(FRONT, .560, .684); d = unit(n * .3 + (0, 0, 1)); o = o - n * .034; c.lathe([(-.010, .010), (.004, .032), (.010, .041), (.014, .043), (.013, .046)], 28, BOWL, at=o, axis=d, mirror=True); c.disc(o + d * .002, d, .034, BULB, seg=24, dome=.016, mirror=True)
        if hi: tiles(c, *K.trace(FRONT, [(.490 + i * .021, .6165 - .001 * i) for i in range(7)], -.012), (.0085, .0035), BLINK)
    else: q, n = K.trace(FRONT, [(.750, .755), (.690, .700), (.600, .640), (.50, .620)], .003); c.tube(q, .009, DRL, n=4, mirror=True, up=n, flat=.6) # the lamps still shine from afar
    # grille: a chrome frame, upright fins, three blades on either side of the crest
    gr = outline(*[(x * s, y, r) for s, l in ((1, 1), (-1, -1)) for x, y, r in ((0, .764, .6), (.395, .756, .02), (.432, .745, .02), (.451, .720, .02), (.449, .692, .03), (.432, .655, .04), (.396, .615, .05), (.340, .580, .06), (.262, .552, .08), (.150, .531, .10), (0, .521, .5))[1:-1][::l]]); gr = outline(*[(q[0], q[1] + .012 * (1 - min(1, abs(q[0]) / .43) ** 2) * (1 if q[1] > .7 else -1), 0) for q in np.concatenate([np.linspace(a, b, 5)[:-1] for a, b in zip(gr, np.roll(gr, -1, 0))])])
    hollow(c, K, FRONT, gr, (0, 0, -.060), PLASTIC, HONEY, face=.05, rim=(.013, .014, .016)[lod], rimpart=CHROME, where=lambda q: q[:, 2] > 1.9)
    if lod < 2:
        for y, x in ((.712, .418), (.652, .390), (.592, .325)): q, n = K.trace(FRONT, [(t, y + .010 * (1 - t / x)) for t in np.linspace(.050, x, 8)], -.012); c.tube(q, .0085, CHROME, n=8, mirror=True, up=n, flat=.55)
        if hi:
            for x in np.arange(.025, .42, .025): b = np.interp(x, (0, .19, .312, .396, .437), (.519, .535, .570, .626, .680)) + .014; a = .748; m, n = K.trace(FRONT, [(x, b), (x, (a + b) / 2), (x, a)], -.030); c.tube(m, .0028, BLACK, n=4, mirror=True, up=(0, 0, 1), flat=2.2)
        b, n = K.ray(FRONT, 0, .648); badge(c, b + (0, 0, -.006), unit(n + (0, 0, 1)), (0, 1, 0), crest(1.75), .012); b, n = K.ray(TOP, 0, 2.07); badge(c, b, n, (0, .4, -1), crest(.36), .003)
    # openings of the front bumper
    fr = lambda q: q[:, 2] > 1.7; ve = outline((.545, .494, .03), (.800, .462, .03), (.806, .335, .02), (.700, .312, .06), (.560, .318, .05), (.446, .398, .04)); hollow(c, K, FRONT, ve, (-.03, 0, -.070), PLASTIC, HONEY, face=.03, rim=.005, rimpart=BLACK, where=fr)
    lo = outline((-.470, .304, .008), (-.365, .358, .04), (.365, .358, .04), (.470, .304, .008)); hollow(c, K, FRONT, lo, (0, 0, -.06), PLASTIC, UNDER, face=.05, rim=.005, rimpart=BLACK, where=fr)
    if hi: comb(c, K, ve, .018, .050, .030, .0022)
    if lod < 2: q, n = K.trace(FRONT, [(x, .332) for x in np.linspace(-.40, .40, 9)], -.012); c.tube(q, .0055, BLACK, n=6, up=n, flat=1.4); plate(c, .455, K.ray(FRONT, 0, .455)[0][2] + .014, False)
    # rear lamps: three blades of red over a clear strip
    tv = View(.6, 0, -.8); back = lambda q: q[:, 2] < -1.9; tl = lamp(K, tv, (BACK, .688, .936, .012), (SIDE, -2.125, .925, .010), (SIDE, -2.165, .862, .03), (SIDE, -2.300, .775, .06), (BACK, .660, .707, .04), (BACK, .553, .722, .010))
    if lod < 2: hollow(c, K, tv, tl, -tv.d * .040, REDLENS, REDLENS, LENS, rim=.004, rimpart=BLACK, face=.02, where=back)
    else: K.area(tv, tl, REDLENS, face=.02, where=back)
    edge = lambda y: np.interp(y, (.722, .936), (.553, .688)) + .022
    for i, y in enumerate((.895, .845, .800)):
        x0 = edge(y); L = [(x0 + (.815 - x0) * t, y + .020 * t ** 2 - .006) for t in np.linspace(0, 1, 7 if lod < 2 else 4)]; q, n = K.trace(BACK, L, -.012 if lod < 2 else .002); c.tube(q, .0088, TAIL, n=6, mirror=True, up=n, flat=.6)
        if hi: tiles(c, *K.trace(BACK, [(x0 + .012 + (.79 - x0) * t, y + .020 * t ** 2 - .026) for t in np.linspace(0, 1, 9)], -.012), (.0085, .0050), BRAKE)
    if lod < 2: tiles(c, *K.trace(BACK, [(.592 + i * .0215, .7415 + .0009 * i) for i in range(11)], -.010), (.0098, .0070), REVERSE); hi and tiles(c, *K.trace(BACK, [(.640 + i * .0215, .7235) for i in range(8)], -.010), (.0098, .0055), BLINK)
    # chrome bar on the boot, a pocket for the plate, reflectors, dark lower part with the exhausts
    K.area(BACK, outline((-.612, .954, .004), (0, .962, .8), (.612, .954, .004), (.440, .927, .02), (-.440, .927, .02)), CHROME, sink=-.005, where=back, face=.02)
    hollow(c, K, BACK, outline((-.400, .915, .012), (.400, .915, .012), (.300, .728, .04), (-.300, .728, .04)), (0, 0, .013), PAINT, PAINT, where=back, face=.02)
    low = spl((0, .428), (.42, .426), (.52, .424), (.72, .408), (.84, .350), (.93, .30)); K.area(BACK, lambda p: np.maximum(p[..., 1] - low(np.abs(p[..., 0])), (p[..., 2] + 2.02) * .8), PLASTIC, where=lambda q: (q[:, 2] < -1.9) & (q[:, 1] < .5), face=-.7)
    ex = outline((.448, .392, .010), (.625, .394, .04), (.722, .372, .025), (.735, .338, .012), (.560, .334, .03)); hollow(c, K, BACK, ex, (0, 0, .07), CHROME, UNDER, on=(PLASTIC,), where=lambda q: q[:, 2] < -2.0, face=.0, rim=.009, rimpart=CHROME)
    if lod < 2:
        plate(c, .826, K.ray(BACK, .16, .750)[0][2] - .004); bar(c, K, BACK, (.522, .545), (.778, .532), .0095, REDLENS, 8, .000, flat=.35); q, n = K.trace(BACK, [(x, .372) for x in np.linspace(-.40, .40, 9)], .002); c.tube(q, .006, BLACK, n=6, up=n, flat=.6); b, n = K.ray(BACK, 0, 1.000); badge(c, b, n, (0, 1, 0), crest(.86))
        K.area(BACK, outline((-.13, 1.352, .004), (.13, 1.352, .004), (.13, 1.343, .004), (-.13, 1.343, .004)), BRAKE, on=(BLACK, PAINT), where=lambda q: q[:, 2] < -1.0, face=.02)
    # sills, underside
    yb = spl((-2.6, .30), (-2.1, .30), (-1.6, .285), (-1.0, .283), (1.0, .272), (1.4, .272), (1.75, .262), (2.05, .275), (2.35, .285)); K.area(SIDE, lambda p: np.where(p[..., 2] < 1.6, p[..., 1] - yb(p[..., 2]), 1), PLASTIC, face=-2); K.area(FRONT, lambda p: p[..., 1] - .283, PLASTIC, where=lambda q: q[:, 2] > 1.75, face=-2)
    under = lambda p: p[..., 1] - body.bottom(p[..., 2]) - .020; K.cut(under, K.part == PLASTIC); K.part[K.inside(under) & (K.part == PLASTIC)] = UNDER
    # gaps, handles in their hollows, fuel flap
    if lod < 2:
        g = (.0045, .008)[lod]; K.groove(SIDE, outline((.758, .985, .02), (.812, .870, .08), (.815, .722, .2), (.800, .305, .02), (-1.080, .305, .02), (-1.090, .520, .15), (-1.170, .668, .2), (-1.303, .818, .2), (-1.432, .950, .06), (-1.482, 1.030, .02), (-1.42, 1.09, 0), (.70, 1.09, 0)), g, where=lambda q: q[:, 1] < 1.036)
        jB = lambda y: -.318 - .042 * ss(.70, 1.03, y); K.groove(SIDE, lambda p: jB(p[..., 1]) - p[..., 2], g, where=lambda q: (q[:, 1] > .305) & (q[:, 1] < 1.034) & (np.abs(q[:, 2] + .34) < .12))
        K.groove(TOP, outline((-.752, .80, .03), (-.780, 1.30, .3), (-.772, 1.64, .2), (-.735, 1.84, .10), (-.530, 2.085, .06), (-.440, 2.140, .05), (0, 2.165, .9), (.440, 2.140, .05), (.530, 2.085, .06), (.735, 1.84, .10), (.772, 1.64, .2), (.780, 1.30, .3), (.752, .80, .03)), g, where=lambda q: (q[:, 1] > .6) & (q[:, 2] > .4), face=.1)
        K.groove(BACK, outline((-.70, 1.2, 0), (.70, 1.2, 0), (.690, 1.03, .05), (.625, .960, .05), (.513, .730, .15), (.412, .652, .10), (.243, .613, .2), (-.243, .613, .2), (-.412, .652, .10), (-.513, .730, .15), (-.625, .960, .05), (-.690, 1.03, .05)), g, where=lambda q: (q[:, 2] < -1.98) & (q[:, 1] < 1.09), face=.02)
        K.groove(SIDE, lambda p: p[..., 1] - .646 - .062 * ss(-1.77, -2.26, p[..., 2]), g, where=lambda q: (q[:, 2] < -1.80) & (q[:, 2] > -2.31), face=.1); K.groove(SIDE, lambda p: p[..., 1] - .664 - .035 * ss(1.76, 1.90, p[..., 2]), g, where=lambda q: (q[:, 2] > 1.80) & (q[:, 2] < 1.915), face=.1)
        for s in (-.136, -1.158): m = A(s, .930 if s > -1 else .936); hollow(c, K, SIDE, oval(m, .118, .031, a=.01, p=2.3), (-.020, 0, 0), PAINT, PAINT); bar(c, K, SIDE, m - (.121, -.012), m + (.121, .010), .0105, CHROME, 9, .012, flat=.8, seg=10)
        if hi: K.groove(SIDE, oval((-1.80, .800), .072, .072, p=3), .004, .005, where=lambda q: q[:, 0] > 0)
    wells(c, K, body); floor(c, K)
    if lod < 2: lining(c, K, 1.005, (.40, .39, .37))
    k0 = len(c.P); cabin(c, C, T, K); tuck(c, body, k0)
    mirror(c, (.938, 1.080, .455), (.106, .076, .108), (.800, .995, .500), C.eye, PAINT)
    if lod < 2:
        for w in (1, -1): q, n = K.trace(FRONT, [(w * .02 if w > 0 else -.62, 1.050), (w * .32 if w > 0 else -.32, 1.046), (w * .60 if w > 0 else -.04, 1.062)], .014); c.tube(q, .007, WIPER, n=5)
        c.loft([[(w, y - .012, s0), (w * .2, y + h, s1), (-w * .2, y + h, s1), (-w, y - .012, s0)] for w, y, h, s0, s1 in ((.004, 1.452, 0, -.98, -.98), (.030, 1.446, .020, -1.04, -1.06), (.034, 1.436, .054, -1.10, -1.115), (.012, 1.432, .050, -1.12, -1.125))], PAINT)
    lim = (.0004, .0014, .005)[lod], (.16, .35, .55)[lod], (.055, .20, .30)[lod]; [K.thin(*lim) for _ in range(3)]; K.finish(c, *lim); return c
NAME = 'shirogane'
def rim(lod, rear=False): return wheel(lod, R, .246, .248 if not rear else .256, 5, True, cap=crest(.52), split=.20, width=(.026, .021), disc=.180, dark=.80, col=(.64, .64, .66))
def brake(rear=False): return caliper(0, .180, (.30, .30, .31))
