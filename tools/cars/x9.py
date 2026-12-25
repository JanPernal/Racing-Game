# HOKUTO X9: large, stately SUV with a twin upright grille, chrome and a warm cabin.
from kit import *
from cabin import *
from v8 import on, path, folds, done, collars, overhead, spoke, lining, inside
S = Sheet(.0045827, 539, 455, None, None); WB = 1.51, 1.51; R = .400; TRACK = .795, .790; colour = (.008, .016, .070)
shoulder = spl((-2.3, 1.185), (-1.5, 1.172), (0, 1.155), (1.0, 1.140), (1.6, 1.115))
def flank(s, y): # a fine shoulder line, a soft hollow low in the doors, a broad flat lip round the arches
    a = shoulder(s) - y; o = -.009 * ss(0, .010, a) * (1 - ss(.02, .22, a)) * ss(-2.1, -1.5, s) * ss(1.9, 1.3, s) if body.fine else 0; w = np.minimum(np.hypot(s - WB[0], y - R), np.hypot(s + WB[1], y - R))
    return o - .014 * gauss(y - .56, .11) * ss(-1.05, -.6, s) * ss(1.05, .6, s) + .009 * ss(.62, .47, w)
def deck(x, s): return ss(.95, 1.3, s) * ss(2.35, 1.9, s) * .012 * ss(.05, -.05, x - np.interp(s, (1.0, 2.2), (.46, .37))) # raised middle of the bonnet
def extra(d, q): # field for the number plate, set back a little
    x, y, s = q[..., 0], q[..., 1], q[..., 2]; return smax(d, -smax(np.maximum(np.abs(y - .70) - .075, x - .20), s - body.tail(y) - body.sweepR(x) - .014, .012), .008) if body.fine > 1 else d
body = Body(fine=2, wbF=WB[0], wbR=WB[1], R=R, arch=.462, yw=.72, up=.40, low=.12, crown=.03, lip=0, flank=flank, deck=deck, extra=extra, kside=.13, kend=.045, kbot=.05, kcab=.045, kroof=.12,
    bonnet=spl((-2.5, 1.24), (-2.2, 1.27), (0, 1.28), (.9, 1.278), (1.1, 1.264), (1.4, 1.250), (1.6, 1.238), (1.8, 1.220), (2.0, 1.190), (2.1, 1.168), (2.2, 1.142), (2.3, 1.105), (2.4, 1.04)),
    wing=spl((-2.5, 1.22), (-2.2, 1.272), (-1.0, 1.272), (0, 1.250), (.75, 1.222), (1.1, 1.185), (1.5, 1.160), (1.9, 1.130), (2.2, 1.090), (2.4, 1.04)), x0=.45, x1=.88,
    wide=spl((-2.45, .86), (-2.2, .905), (-1.85, .930), (-1.5, .938), (-1.2, .934), (-.8, .920), (0, .913), (.6, .908), (1.0, .912), (1.3, .926), (1.6, .926), (1.9, .908), (2.2, .865), (2.4, .82)),
    bottom=spl((-2.45, .375), (-2.2, .312), (-1.95, .27), (-1.0, .236), (0, .252), (1.0, .238), (1.95, .222), (2.1, .250), (2.3, .315), (2.4, .37)), nose=spl((.22, 2.16), (.30, 2.30), (.38, 2.374), (.48, 2.365), (.56, 2.372), (.8, 2.380), (1.0, 2.374), (1.08, 2.350), (1.16, 2.27)), tail=spl((.26, -1.95), (.34, -2.33), (.41, -2.462), (.50, -2.480), (.60, -2.475), (.70, -2.470), (.80, -2.440), (1.0, -2.452), (1.16, -2.452), (1.26, -2.42), (1.35, -2.36)),
    sweepF=spl((0, 0), (.30, .018), (.50, .055), (.62, .100), (.755, .190), (.83, .285), (.87, .39), (.95, .60)), sweepR=spl((0, 0), (.30, .012), (.50, .040), (.64, .085), (.77, .165), (.845, .28), (.88, .39), (.95, .58)),
    roof=spl((-2.4, 1.70), (-2.2, 1.735), (-1.9, 1.768), (-1.6, 1.788), (-1.2, 1.800), (-.8, 1.808), (-.4, 1.806), (-.1, 1.795), (.1, 1.765), (.2, 1.735), (.3, 1.692), (.4, 1.641), (.6, 1.512), (.8, 1.375), (.95, 1.272), (1.1, 1.165)),
    cab=spl((-2.4, .715), (-2.1, .755), (-1.6, .785), (-.8, .800), (0, .802), (.6, .790), (1.0, .765)), belt=1.25, lean=.27, lean2=.12, rcrown=.06, cabf=1.2, cabe=-2.6, cabr=spl((1.0, -2.40), (1.20, -2.40), (1.30, -2.365), (1.46, -2.275), (1.65, -2.165), (1.75, -2.105), (1.85, -2.045)))
box_ = (0, .10, -2.62), (1.05, 1.88, 2.5)
C = Cabin(.38, -.17, .720, -.30, 1.420, .885, .43, 1.262, .735, 1.225, -1.48, .320, 1.118, floor=.42, mirror=(0, .085, .52), shelf=(1.225, -2.2))
T = style(hide=(.33, .125, .045), insert=SUEDE, insertcol=(.36, .145, .055), stitch=(.62, .42, .26), accent=(.33, .125, .045), dials='twin', screen=(.180, .054), screenpos='high', trim=WOOD, vents='slot', seat='lounge', gear='', rear=True, toggles=False, carpet=(.030, .023, .018), metal=(.62, .62, .63), console=.03)
IVORY, PETROL, SILVER = (.70, .66, .56), (.012, .16, .15), (.62, .62, .60)
def seal(k=1): # ring with three bent blades in petrol on ivory and a star in the middle
    disc = lambda r, n=28: oval((0, 0), r * k, r * k, n=n); out = [(disc(.0345), CHROME, (1, 1, 1)), (disc(.0320), ENAMEL, (.012, .012, .014)), (disc(.0215), ENAMEL, IVORY)]
    for i in range(3): a = i * 2.0944; q = lambda r, b: (r * k * math.cos(a + b), r * k * math.sin(a + b)); out.append((A(q(.004, 0), *[q(.0205, .35 + b) for b in (0, .26, .52, .78, 1.04)], q(.012, .95)), ENAMEL, PETROL))
    for i in range(7): a = i * 2 * math.pi / 7; out.append((A(*[((.0267 * math.cos(a) + r * math.cos(b)) * k, (.0267 * math.sin(a) + r * math.sin(b)) * k) for b, r in ((0, .0022), (1.571, .0022), (3.1416, .0022), (4.712, .0022))]), CHROME, (1, 1, 1))) # seven stars of the Plough
    return out
def fr(*P): return outline(*[((1313 - p[0]) * .0046, (447 - p[1]) * .00477, *p[2:]) for p in P])
def rr(*P): return outline(*[((1313 - p[0]) * .0043, (941 - p[1]) * .00457, *p[2:]) for p in P])
def make(lod):
    body.fine = 2 - lod; c = Car(lod); K = Skin(body, (-1.05, *box_[0][1:]), box_[1], (.052, .075, .125)[lod], fine=(.028, .06, .12)[lod]); hi = lod == 0; K.adapt((.0007, .003, .010)[lod], (.018, .04, .09)[lod], (.16, .30, .6)[lod], lambda p: (p[:, 1] > .2) & (np.minimum(np.hypot(p[:, 2] - WB[0], p[:, 1] - R), np.hypot(p[:, 2] + WB[1], p[:, 1] - R)) > .42))
    back = lambda q: q[:, 2] < -1.9; front = lambda q: q[:, 2] > 1.75; high = lambda p: np.abs(p[..., 0]) > .5; skin = [PAINT]
    if lod < 2: folds(K, skin, lambda p: p[..., 1] - shoulder(p[..., 2]) - .001, .012, lambda p: high(p) & (np.abs(p[..., 2] + .2) < 1.75) & (p[..., 1] < 1.25))
    # windows in a chrome frame that broadens towards the back
    K.area(SIDE, S.side((366, 191, .01), (400, 159, .2), (430, 130, .2), (460, 109, .2), (490, 94, .2), (522, 85, .3), (565, 80, .4), (620, 77.5, .4), (800, 76, .4), (900, 80, .3), (938, 86, .06), (957, 106, .06), (985, 163, .05), (972, 178, .05), (800, 183, .5), (600, 187, .4)), CHROME, on=skin, fine=.03)
    glass = pane(c, K, SIDE, S.side((377, 187.5, .01), (404, 160.5, .2), (433, 133, .2), (463, 112, .2), (492, 97.5, .2), (524, 88, .3), (565, 83, .4), (620, 80.5, .4), (800, 79, .4), (890, 83, .3), (922, 88, .05), (935, 103, .05), (962, 162, .03), (950, 176, .04), (800, 179.5, .5), (600, 183.5, .4)), rim=.012, framepart=CHROME)
    for x, y, k, w in ((605, 130, .13, .062), *(((766, 130, .02, .011),) if lod < 2 else ()), (804, 130, -.19, .042)): mid = lambda p: p[..., 2] - (S.mid - x) * S.k + (p[..., 1] - (S.g - y) * S.k) * k; pil = lambda p: np.abs(mid(p)) - w; K.cut(mid, K.part == glass) if lod else None; K.cut(pil, K.part == glass); K.part[(K.part == glass) & K.inside(pil)] = BLACK
    pane(c, K, FRONT, outline((-.725, 1.272, .04), (-.590, 1.665, .06), (0, 1.700, .5), (.590, 1.665, .06), (.725, 1.272, .04), (0, 1.292, .6)), rim=.040, where=lambda q: (q[:, 2] > .1) & (q[:, 2] < 1.15), deep=.06)
    pane(c, K, BACK, outline((-.665, 1.262, .03), (-.580, 1.640, .06), (0, 1.665, .5), (.580, 1.640, .06), (.665, 1.262, .03)), rim=.045, where=lambda q: (q[:, 2] < -1.9) & (q[:, 1] > 1.2), face=.05, deep=.06)
    if lod < 2:
        g = pane(c, K, TOP, outline((-.47, .08, .06), (.47, .08, .06), (.46, -1.72, .06), (-.46, -1.72, .06)), part=TINT, rim=.045, where=lambda q: q[:, 1] > 1.6)
        for s in (-.52, -1.13): f = lambda p, s=s: np.abs(p[..., 2] - s) - .022; K.cut(f, K.part == g); K.part[(K.part == g) & K.inside(f)] = BLACK
    # twin grille: two upright frames with rods
    kid = outline((.024, 1.075, .05), (.440, 1.080, .07), (.492, 1.030, .06), (.486, .690, .10), (.385, .565, .09), (.024, .562, .05)); hollow(c, K, FRONT, kid, (0, 0, -.07), PLASTIC, HONEY, face=.1, where=front)
    q, n = K.trace(FRONT, kid[::1 if hi else 3], .004); c.tube(q, [.0165] * len(q) if hi else .0165, CHROME, n=8 if hi else 6, closed=True, mirror=True, flat=1.2, up=n)
    for i in range(9 if lod < 2 else 0): x = .068 + i * .0465; a, b = .588 + max(0, x - .375) * 1.05, 1.058 - max(0, x - .43) * .8; bar(c, K, FRONT, (x, a), (x, b), .0068, CHROME, 2, -.012, flat=1.7, seg=6)
    # lamps
    hd = View(.40, .20, .88); lens = on(K, hd, (FRONT, .522, 1.052, .006), (FRONT, .522, 1.010, .01), (FRONT, .590, .966, .02), (FRONT, .79, .975, .03), (SIDE, 1.96, 1.004, .05), (SIDE, 1.855, 1.072, .006), (SIDE, 1.97, 1.080, .02), (FRONT, .72, 1.078, .05)); hollow(c, K, hd, lens, -hd.d * .05, BLACK, BLACK, LENS, rim=.005, rimpart=CHROME if hi else BLACK, face=.05)
    for L, r in (([(FRONT, .535, 1.020), (FRONT, .64, 1.024), (FRONT, .75, 1.030), (SIDE, 2.03, 1.034), (SIDE, 1.93, 1.056)], .0085), ([(FRONT, .57, 1.046), (FRONT, .645, 1.053)], .0055), ([(FRONT, .675, 1.056), (FRONT, .78, 1.058)], .0055)): c.tube(path(K, L, -.013 if lod < 2 else .004), r, DRL, n=6, flat=.8, mirror=True)
    if lod < 2:
        for x, y in ((.60, .992), (.665, .993), (.73, .996)): p, n = K.ray(FRONT, x, y); o = p - hd.d * .036; c.box(o, (.026, .013, .012), CHROME, axes=[hd.u, hd.v, hd.d], mirror=True); c.disc(o + hd.d * .013, hd.d, .0115, BULB, seg=14, dome=.005, mirror=True)
        c.tube(path(K, [(SIDE, 2.02, 1.012), (SIDE, 1.95, 1.026)], -.010), .004, BLINK, n=5, mirror=True)
    # four more lamps in a dark field in each cheek
    fd = View(.55, 0, .83); field = on(K, fd, (FRONT, .580, .905, .025), (FRONT, .580, .655, .025), (SIDE, 2.085, .655, .02), (SIDE, 2.085, .905, .02)); hollow(c, K, fd, field, -fd.d * .055, PLASTIC, BLACK, LENS if hi else None, rim=.007, rimpart=BLACK, face=.05) if lod < 2 else K.area(fd, field, BLACK, face=.05)
    if lod < 2:
        for y in (.720, .840):
            for x in (.635, .735):
                p, n = K.ray(FRONT, x, y); o = p - fd.d * .038; e = oval((0, 0), .040, .036, p=4, n=16 if hi else 10); ring = lambda k, z: o + e[:, :1] * k * fd.u + e[:, 1:] * k * fd.v + fd.d * z; c.loft([ring(1, -.01), ring(1.02, .010), ring(.94, .012), ring(.80, -.004)], CHROME, caps=False, mirror=True); c.disc(o - fd.d * .004, fd.d, .031, BOWL, seg=14, mirror=True); c.disc(o, fd.d, .018, BULB, seg=14, dome=.010, mirror=True)
        bar(c, K, FRONT, (.592, .780), (.785, .780), .004, CHROME, 5, -.004)
    else:
        for x, y in ((.635, .720), (.735, .720), (.635, .840), (.735, .840)): p, n = K.ray(FRONT, x, y); c.disc(p + n * .006, n, .026, BULB, seg=6, mirror=True)
    # lower mouth in a chrome bracket
    lip = lambda p: p[..., 1] - .338; K.cut(lip, front(K.mids())); K.part[K.inside(lip) & front(K.mids()) & np.isin(K.part, skin)] = PLASTIC
    hollow(c, K, FRONT, fr((1330, 347, 0), (1205, 345, .02), (1142, 343, .015), (1139, 366, .015), (1205, 369, .02), (1330, 369, 0)), (0, 0, -.06), PLASTIC, HONEY, face=.05, where=front)
    u = lambda *P: K.trace(FRONT, np.array(P), .004)
    q, n = u((.44, .500), (.60, .506), (.755, .512), (.792, .500), (.802, .470), (.800, .400), (.785, .368), (.74, .354), (.56, .350), (.46, .352), (.36, .358), (0, .358)); c.tube(q, [.006, .010, .012, .013, .013, .013, .013, .013, .012, .011, .010, .010], CHROME, n=8, mirror=True, flat=1.1, up=n)
    if lod < 2:
        bar(c, K, FRONT, (.002, .430), (.77, .430), .0045, CHROME, 10 if hi else 5, -.012)
        for x in (.15, .36, .52): bar(c, K, FRONT, (x, .385), (x, .470), .005, PLASTIC, 2, -.025)
        K.area(FRONT, outline((-.50, .325, .02), (.50, .325, .02), (.42, .270, .03), (-.42, .270, .03)), BRUSHED, on=(PLASTIC,), where=front, face=-.6)
    # tail: an upright lamp on each corner with an arm into the tailgate and one into the flank
    K.area(BACK, rr((1172, 702, .003), (1236, 703, .003), (1224, 718, .006), (1172, 719, .003)), BLACK, sink=.003, on=skin, where=back, face=.05)
    rd = View(.62, 0, -.78); cor = on(K, rd, (BACK, .600, 1.232, .006), (BACK, .604, .800, .01), (SIDE, -2.250, .790, .006), (SIDE, -2.335, .860, .02), (SIDE, -2.315, 1.085, .03), (SIDE, -2.165, 1.150, .012), (SIDE, -2.300, 1.165, .012), (SIDE, -2.345, 1.232, .006)); K.area(rd, cor, BLACK, sink=.003, on=skin, where=back, face=.05)
    arm = on(K, rd, (BACK, .628, 1.222, .001), (BACK, .650, 1.222, .001), (BACK, .702, 1.140, .012), (BACK, .712, .860, .014), (BACK, .752, .812, .001), (BACK, .684, .806, .010), (BACK, .674, .862, .010), (BACK, .672, 1.130, .012)); K.area(rd, arm, TAIL, on=(BLACK,), where=back, face=.05, fine=.028)
    K.area(BACK, rr((1169, 707, .002), (1229, 708, .002), (1223, 713, .002), (1169, 713, .002)), TAIL, on=(BLACK,), where=back, face=.05, fine=.028)
    if lod < 2:
        for V, P, part in ((rd, ((BACK, .618, 1.05), (BACK, .660, 1.05), (BACK, .664, .93), (BACK, .618, .93)), BRAKE), (rd, ((BACK, .618, .915), (BACK, .664, .915), (BACK, .664, .870), (BACK, .618, .870)), REVERSE), (rd, ((SIDE, -2.215, 1.143), (SIDE, -2.300, 1.152), (SIDE, -2.300, 1.105), (SIDE, -2.265, 1.112)), BLINK)): K.area(V, on(K, V, *[(*p, .004) for p in P]), part, on=(BLACK,), where=back, face=.05)
    # lower edges: black, with a strip of chrome above them
    for F, H, w in ((lambda p: p[..., 1] - np.interp(-p[..., 2], (2.0, 2.36), (.440, .505)), .026, lambda m: (m[:, 2] < -1.9)), (lambda p: p[..., 1] - .388, .030, lambda m: np.abs(m[:, 2]) < 1.2)):
        G = lambda p: F(p) - H * ss(-2.42, -2.36, p[..., 2]); K.cut(F, w(K.mids())); K.cut(G, w(K.mids())); s = np.isin(K.part, skin) & w(K.mids()); K.part[K.inside(F) & s] = PLASTIC; K.part[K.inside(G) & ~K.inside(F) & s & (K.mids()[:, 2] < 1.1) & high(K.mids())] = CHROME
    K.area(BACK, rr((1152, 818, .004), (1210, 819, .004), (1208, 826, .004), (1150, 825, .004)), REDLENS, on=skin, where=back, face=.03)
    hollow(c, K, BACK, outline((.440, .418, .02), (.680, .418, .025), (.690, .372, .02), (.665, .326, .02), (.505, .326, .02)), (0, 0, .08), PLASTIC, UNDER, on=(PLASTIC,), rim=.016, rimpart=CHROME, where=back, face=-.1)
    q, n = K.trace(BACK, np.array(((0, .432), (.30, .432), (.41, .440), (.47, .458), (.60, .462), (.70, .456), (.735, .425), (.725, .37))), .003); c.tube(q, [.010, .010, .011, .012, .012, .012, .011, .007], CHROME, n=8, mirror=True, up=n)
    if lod < 2: K.area(BACK, outline((-.40, .405, .02), (.40, .405, .02), (.47, .350, .02), (-.47, .350, .02)), BRUSHED, on=(PLASTIC,), where=back, face=-.3); plate(c, .70, min(-2.480, *(K.ray(BACK, .1, .70 + k)[0][2] - .008 for k in (-.08, 0, .08))))
    # doors, bonnet, tailgate
    side = lambda P: (lambda p: p[..., 2] - np.interp(-p[..., 1], [(y - S.g) * S.k for _, y in P], [(S.mid - x) * S.k for x, _ in P]))
    if lod < 2:
        g = (.0045, .008)[lod]; body_ = (*skin, PLASTIC, CHROME)
        for P in (((372, 189), (357, 202), (352, 230), (351, 330), (357, 402)), ((597, 183), (590, 228), (588, 262), (588, 402)), ((821, 176), (829, 200), (828, 222), (822, 268))): x = S.mid - P[1][0]; K.groove(SIDE, side(P), g, on=body_, where=lambda q, x=x, lo=(S.g - P[-1][1]) * S.k, up=(S.g - P[0][1]) * S.k: (np.abs(q[:, 2] - x * S.k) < .2) & (q[:, 1] > lo) & (q[:, 1] < up) & high(q))
        K.groove(TOP, outline((.44, 2.335, .10), (.70, 2.19, .08), (.835, 1.87, .15), (.850, 1.35, .2), (.765, .92, 0), (-.765, .92, 0), (-.850, 1.35, .2), (-.835, 1.87, .15), (-.70, 2.19, .08), (-.44, 2.335, .10)), g, on=skin, where=lambda q: (q[:, 1] > .9) & (q[:, 2] > 1.06))
        K.groove(BACK, outline((-.602, 1.5, 0), (.602, 1.5, 0), (.602, .545, .08), (-.602, .545, .08)), g, on=(*skin, BLACK), where=lambda q: (q[:, 2] < -2.1) & (q[:, 1] < 1.25) & (q[:, 1] > .5), face=.05)
        for x, y in ((527, 214), (762, 211)): # flush handles in a chrome line
            K.area(SIDE, S.side((x, y, .012), (x + 45, y - .5, .012), (x + 45, y + 13, .012), (x, y + 13.5, .012)), PAINT, on=skin, rim=.0045, rimpart=CHROME)
    K.part[(K.norms()[:, 1] < -.75) & (K.mids()[:, 1] < .40) & np.isin(K.part, (*skin, PLASTIC))] = UNDER
    wells(c, K, body)
    # rails, rear wing over the window, aerial
    st = np.array(((.13, 1.722), (.05, 1.765), (-.10, 1.812), (-.30, 1.834), (-.8, 1.842), (-1.3, 1.838), (-1.62, 1.824), (-1.80, 1.800), (-1.90, 1.765), (-1.96, 1.735))); c.tube([(.612 - .010 * ss(-1.3, -1.9, s), y, s) for s, y in st], [.010, .015, .016, .015, .015, .015, .015, .015, .013, .008], BRUSHED, (.72, .72, .73), n=8, flat=1.25, mirror=True, up=(0, 1, 0))
    if lod < 2: [c.box((.608, 1.795, s), (.010, .038, .045), PLASTIC, mirror=True) for s in (-.55, -1.15)]
    x = np.array((0, .20, .40, .52, .580, .605)); y = np.array((1.748, 1.746, 1.738, 1.725, 1.705, 1.660)); e = np.array((2.325, 2.322, 2.305, 2.285, 2.255, 2.215)); c.loft([[(a, b - .012, -2.02), (a, b + .006, -2.12), (a, b - .016, -q), (a, b - .032, -q + .006), (a, b - .055, -2.13)] for a, b, q in zip(x, y, e)], PAINT, mirror=True)
    if lod < 2: r_ = float(body.roof(-1.85)); c.loft([[(math.sin(t) * w * k, h, m + math.cos(t) * l * k) for t in np.arange(10) * math.pi / 5] for k, h, w, l, m in ((1, r_ - .02, .032, .10, -1.85), (.9, r_ + .012, .023, .095, -1.86), (.62, r_ + .040, .013, .08, -1.89), (.35, r_ + .058, .007, .07, -1.915))], PAINT); lining(c, K, 1.20, col=(.20, .17, .14))
    inside(c, C, T, K, body)
    door_mirror(c, (.965, 1.305, .52), (.112, .078, .100), (.815, 1.215, .54), C.eye)
    if hi: trim_(c); overhead(c, body, .15, .34); collars(c, K)
    if lod < 2:
        for w in (1, -1): q, n = K.trace(FRONT, [(w * .02 if w > 0 else -.62, 1.285), (w * .32 if w > 0 else -.32, 1.292), (w * .62 if w > 0 else -.02, 1.305)], .012); c.tube(q, .007, WIPER, n=5)
        b, n = K.ray(TOP, 0, 2.235); badge(c, b, n, (0, .4, -1), seal(1.2)); b, n = K.ray(BACK, 0, 1.085); badge(c, b, n, (0, 1, 0), seal(1.6)); q, n = K.trace(BACK, [(0, 1.300), (.20, 1.306), (.42, 1.312)], .014); c.tube(q, [.012, .008, .006], WIPER, n=6); c.box(q[0], (.030, .018, .020), PLASTIC); K.area(BACK, outline((-.18, 1.635, 0), (.18, 1.635, 0), (.18, 1.642, 0), (-.18, 1.642, 0)), BRAKE, on=(BLACK,), face=.02) if hi else None
    done(c, K, ((.0009, .28, .14), (.0032, .4, .30), (.010, .8, .5))[lod]); return c
def trim_(c): # ambient light under the wood, crystal selector, cup holders
    c.inside = True; z = C.dashR + .010; y = C.dashY - .165; h = C.hipY - .05 + T.console; X = C.width; c.tube([(-X, y, z), (0, y, z - .003), (X, y, z)], .0026, AMBIENT, (1, .50, .16), n=5)
    c.tube([(X + .004, C.belt - .152, C.dashF - .12), (X + .004, C.belt - .152, 0), (X + .004, C.belt - .152, C.hipS - .22)], .0024, AMBIENT, (1, .50, .16), n=5, mirror=True)
    s = C.hipS + .36; c.lathe([(.030, .012), (.050, .021), (.085, .024), (.105, .017), (.108, .0001)], 8, BOWL, (1, 1, 1), (0, h, s), (0, 1, 0), smooth=False)
    for k in (-1, 1): c.lathe([(.004, .046), (.008, .043), (.006, .039), (-.03, .037)], 22, BRUSHED, T.metal, (k * .0, h, C.hipS + .49 + k * .048), (0, 1, 0)); c.disc((0, h + .0055, C.hipS + .49 + k * .048), (0, 1, 0), .038, UNDER, (.01, .01, .01), 22)
    c.inside = False
NAME = 'hokuto'
def rim(lod, rear=False): # ten pairs of slender blades
    c = wheel(lod, R, .305, .285, 0, cap=seal(.75), col=(.62, .62, .64), disc=.19); X = .285 / 2 - .022
    for i in range(10):
        for k in (-1, 1): a = i * math.pi / 5 + math.pi / 2; spoke(c, X, [(.048, a + k * .13, .018, -.020), (.150, a + k * .078, .022, -.006), (.299, a + k * .112, .036, .002)] if not lod else [(.048, a + k * .13, .018, -.020), (.299, a + k * .112, .036, .002)], ((.66, .66, .68), (.40, .40, .42)))
    return c
def brake(rear=False): return caliper(0, .19, (.05, .05, .055))
