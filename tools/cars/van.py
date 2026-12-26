# TSUBAME ("swallow"): an ordinary white family van with a big raked windscreen, three rows of windows and a chrome belt line.
from kit import *
from cabin import *
from rs import tuck, lining
from v8 import on, path, folds, done, inside, overhead, spoke
WB = 1.38, 1.38; R = .330; TRACK = .792, .794; colour = (.80, .80, .78)
blade = spl((-.98, .700), (-.917, .650), (-.70, .534), (-.445, .428), (-.263, .398), (.045, .385), (.45, .380)); flick = spl((-2.26, .685), (-2.15, .698), (-2.02, .735), (-1.90, .820), (-1.79, .930)) # the folds along the doors and below the tail lamps
screen = lambda x: .10 * x * x # how far the windscreen draws back towards its sides
hatch = spl((0, 0), (.25, .015), (.45, .060), (.60, .130), (.70, .200), (.80, .300), (.88, .43)) # and the rear window
ledge = lambda e, a, b: np.where(e > 0, np.exp(-(e / a) ** 2), 1 - ss(0, -b, e)) # hollow above a line, out again just below it
class Van(Body): # one volume: the outline of bonnet, windscreen, roof and tail is cut by one pair of sides, so that no seam runs along the belt
    def __call__(b, p):
        x, y, s = np.abs(p[..., 0]), p[..., 1], p[..., 2]; d = y - b.yw; W = b.wide(s) - np.where(d > 0, b.ups(s), b.low * (1 + 3 * ss(-1.5, -1.9, s))) * d * d
        wd = np.minimum(np.hypot(s - b.wbF, y - b.R), np.hypot(s + b.wbR, y - b.R)); W = W + b.lip * gauss(wd - b.arch - .012, .035) * (y > .2)
        W = W - .021 * ledge(y - blade(s), .20, .050) * ss(-1.00, -.80, s) * ss(.55, -.05, s)
        side = smax(x - W, (x - b.cab(s) + b.lean * (y - b.belt) + .17 * np.maximum(y - b.belt, 0) ** 2) * .95, .13 - .08 * ss(-1.2, -1.8, s)) - .026 * gauss(y - 1.01, .06) * ss(-1.55, -1.78, s) # the tail lamps stand proud
        t = ss(b.x0, b.x1, x); T = b.bonnet(s) * (1 - t) + b.wing(s) * t - b.crown * x * x
        h = smax((y - T) * .92, smax((s - b.nose(y) + b.sweepF(x)) * .8, (b.tail(y) + b.sweepR(x) - s) * .8, .01), b.kend)
        c = smax((y - b.roof(s + screen(x) * ss(-.2, .5, s)) + (b.rcrown + .08 * ss(.6, -1.4, s)) * x * x) * .85, (b.cabr(y) + hatch(x) - s) * .85, .035); c = np.maximum(c, s - b.cabf)
        o = smax(side, smin(h, c, b.kcab), b.kside); o = o + .011 * ledge(y - flick(s), .11, .06) * ss(-1.74, -1.90, s) * ss(.36, .62, x) * ss(.96, .86, y)
        return smax(o, b.bottom(s) - y, b.kbot)
body = Van(wbF=WB[0], wbR=WB[1], R=.380, arch=.368, yw=.55, ups=spl((-2.3, 0.2), (-1.8, 0.09), (-1.4, 0.05), (0, 0.02), (0.8, 0.08), (1.4, 0.38), (2.3, 0.33)), low=.22, crown=.03, lip=.007, kside=.075, kend=.06, kbot=.05, kcab=.035, rcrown=.06,
    bonnet=spl((-2.4, 1.02), (-2.2, 1.05), (-1.8, 1.06), (0.9, 1.09), (1.3, 1.09), (1.5, 1.064), (1.69, 1.0078), (1.9, 0.9439), (2.05, 0.8804), (2.16, 0.8393), (2.24, 0.79), (2.34, 0.72)),
    wing=spl((-2.4, 1.00), (-2.2, 1.03), (-1.8, 1.05), (.9, 1.05), (1.30, 1.040), (1.47, 1.015), (1.60, .988), (1.72, .955), (1.90, .895), (2.02, .850), (2.13, .800), (2.30, .70)), x0=.45, x1=.90,
    wide=spl((-2.35, 0.77), (-2, 0.84), (-1.75, 0.89), (-1.5, 0.932), (-1.2, 0.938), (-0.8, 0.922), (0, 0.912), (0.8, 0.915), (1.15, 0.925), (1.45, 0.925), (1.8, 0.889), (2.1, 0.834), (2.35, 0.77)),
    bottom=spl((-2.35, .33), (-2.2, .275), (-2.0, .245), (-1.75, .235), (-1.0, .20), (1.0, .20), (1.7, .215), (2.1, .225), (2.35, .25)),
    nose=spl((0.1, 2.14), (0.2, 2.225), (0.26, 2.285), (0.32, 2.322), (0.38, 2.323), (0.46, 2.329), (0.54, 2.337), (0.6, 2.334), (0.67, 2.314), (0.73, 2.287), (0.79, 2.25), (0.86, 2.19), (0.95, 2.08)),
    tail=spl((0.2, -1.98), (0.26, -2.12), (0.32, -2.245), (0.38, -2.3), (0.44, -2.314), (0.485, -2.31), (0.53, -2.29), (0.575, -2.262), (0.63, -2.241), (0.72, -2.234), (0.85, -2.234), (0.95, -2.238), (1.02, -2.234), (1.1, -2.205), (1.2, -2.13)),
    sweepF=spl((0, 0), (.2, .010), (.35, .036), (.50, .087), (.64, .170), (.70, .220), (.78, .305), (.86, .430), (.92, .60)), sweepR=spl((0, 0), (.25, .015), (.45, .064), (.60, .132), (.72, .19), (.80, .250), (.87, .345), (.93, .54)),
    roof=spl((-2.4, 1.44), (-2.1, 1.522), (-1.93, 1.562), (-1.8, 1.588), (-1.64, 1.6088), (-1.42, 1.6306), (-1.198, 1.6477), (-0.976, 1.6587), (-0.75, 1.6618), (-0.53, 1.6614), (-0.31, 1.6574), (-0.1, 1.6453), (0.1, 1.6236), (0.3, 1.5867), (0.5, 1.5323), (0.689, 1.4645), (0.911, 1.3604), (1.133, 1.2451), (1.355, 1.1254), (1.5, 1.036), (1.65, 0.94), (1.8, 0.84)),
    cab=spl((-2.3, 0.7), (-1.9, 0.771), (-1.5, 0.85), (-1, 0.888), (0, 0.886), (0.5, 0.857), (1, 0.829), (1.34, 0.824), (1.7, 0.822)), belt=1.04, lean=.31, cabf=1.62,
    cabr=spl((0.9, -2.215), (1.04, -2.213), (1.12, -2.18), (1.2, -2.139), (1.3, -2.074), (1.4, -2.007), (1.5, -1.946), (1.6, -1.88), (1.7, -1.8)))
box_ = (0, .08, -2.42), (1.05, 1.72, 2.42)
C = Cabin(.375, -.02, .610, -.14, 1.245, 1.13, .60, 1.062, .790, 1.060, -1.22, .475, .920, floor=.30, mirror=(0, .115, .50), shelf=(1.02, -2.08))
T = style(hide=(.040, .040, .043), insert=CLOTH, insertcol=(.17, .17, .18), stitch=(.16, .16, .17), accent=(.30, .30, .31), dials='twin', trim=BRUSHED, trimcol=(.30, .30, .31), screen=(.100, .056), screenpos='top', vents='square', seat='lounge', gear='stick', rear=True, toggles=False, console=-.02)
LINING = .40, .39, .36
def swallow(k=1): # a swallow in a bank: swept wings, then the body with its forked tail; on a dark six-sided plate
    r = lambda *P: np.array([(x * .906 + y * .423, y * .906 - x * .423) for x, y in P]) * k; o = outline((-.050, 0), (-.033, .034), (.033, .034), (.050, 0), (.033, -.034), (-.033, -.034), r=.006) * k
    return [(o, CHROME, (1, 1, 1)), (o * .90, ENAMEL, (.012, .014, .020)), (r((-.040, -.007), (-.014, .005), (.014, .005), (.040, -.007), (.023, .012), (.006, .016), (-.006, .016), (-.023, .012)), CHROME, (1, 1, 1)), (r((0, .027), (-.005, .019), (-.0045, .000), (-.013, -.029), (0, -.010), (.013, -.029), (.0045, .000), (.005, .019)), CHROME, (1, 1, 1))]
def strip(c, K, V, X, top, bot, h, part=CHROME, d=.004, **k): # a flat moulding between two lines over x, a little rounded in front
    R_ = []
    for x in X: a, b = top(x), bot(x); R_.append([K.ray(V, x, a + (b - a) * t)[0] + V.d * z for t, z in ((0, -d), (.04, h * .5), (.25, h), (.75, h), (.96, h * .5), (1, -d))])
    c.loft(R_, part, **k)
def grid(c, K, P, w, h, sag, off, r=.0035): # mesh of wide cells before the dark opening: bars that follow the lower edge, and uprights
    ok = lambda L: sd(P, np.abs(np.array(L)) * (1, 1)) < -.004; x1 = P[:, 0].max(); y0, y1 = P[:, 1].min(), P[:, 1].max(); y_ = lambda j, x: y0 + j * h + sag * x * x; n = int((y1 - y0) / h) + 1
    def lay(L): # the longest stretch of a line that lies inside the opening
        m = np.where(ok(L))[0]
        if len(m) > 1: q, u = K.trace(FRONT, [L[m[0]], L[m[-1]]] if L[0][0] == L[1][0] else [L[i] for i in m[::2]] + [L[m[-1]]] * (len(m) % 2 == 0), -off); c.tube(q, r, BLACK, n=4, mirror=True, up=u, flat=1.6)
    for j in range(1, n + 1): lay([(x, y_(j, x)) for x in np.linspace(.001, x1, 25)])
    for i in range(int(x1 / w) + 1): x = (i + .5) * w; lay([(x, y) for y in np.linspace(y0, y1, 41)])
def make(lod):
    c = Car(lod); hi = lod == 0; K = Skin(body, (-1.05, *box_[0][1:]), box_[1], (.050, .072, .115)[lod], fine=(.028, .06, .12)[lod]); K.adapt((.0007, .003, .010)[lod], (.017, .04, .09)[lod], (.16, .30, .6)[lod], lambda p: (p[:, 1] > .27) & (np.minimum(np.hypot(p[:, 2] - WB[0], p[:, 1] - body.R), np.hypot(p[:, 2] + WB[1], p[:, 1] - body.R)) > .34))
    front = lambda q: q[:, 2] > 1.5; back = lambda q: q[:, 2] < -1.65; high = lambda q: np.abs(q[..., 0]) > .5; skin = [PAINT]; line_ = lambda P: (lambda a: np.interp(a, *np.array(sorted(P)).T)); all_ = lambda *k: (*skin, *k)
    if lod < 2: folds(K, skin, lambda p: p[..., 1] - blade(p[..., 2]), .050, lambda p: high(p) & (np.abs(p[..., 2] + .32) < .64)); folds(K, skin, lambda p: p[..., 1] - flick(p[..., 2]), .055, lambda p: high(p) & (p[..., 2] < -1.86) & (p[..., 1] < .90)) # their strips keep the creases straight
    # side windows: one dark band with the pillars, a chrome strip below it that broadens and climbs behind the last window, five panes
    top = (-1.604, 1.472, .02), (-1.241, 1.512, .3), (-1.078, 1.534, .3), (-.657, 1.557, .4), (-.210, 1.561, .4), (.089, 1.539, .3), (.302, 1.501, .3), (.537, 1.411, .3), (.809, 1.299, .3), (1.086, 1.158, .3)
    K.area(SIDE, outline((1.356, .961, .002), (.855, 1.007, .3), (.526, 1.027, .4), (-.200, 1.080, .4), (-.861, 1.124, .4), (-1.266, 1.141, .3), (-1.572, 1.197, .1), (-1.726, 1.246, .03), (-1.748, 1.291, .05), (-1.723, 1.366, .1), (-1.660, 1.470, .02), (-1.60, 1.466, 0), (-1.60, 1.24, 0), (-1.2, 1.18, 0), (.5, 1.07, 0), (1.31, .990, 0)), CHROME, where=high, fine=(.028, .05, .1)[lod])
    K.area(SIDE, outline((1.322, .986, .004), (.855, 1.024, .3), (.526, 1.045, .4), (-.200, 1.100, .4), (-.862, 1.140, .4), (-1.268, 1.155, .3), (-1.446, 1.192, .1), (-1.672, 1.260, .03), (-1.695, 1.290, .04), (-1.683, 1.354, .1), (-1.622, 1.458, .02), *top), BLACK, on=(PAINT, CHROME), where=high)
    for P, part in (((1.142, 1.034, .012), (1.132, 1.082, .02), (.850, 1.243, .3), (.552, 1.397, .012), (.526, 1.372, .015), (.855, 1.052, .02)), GLASS), (((.745, 1.062, .015), (.573, 1.215, .2), (.303, 1.455, .12), (.090, 1.511, .2), (-.208, 1.526, .02), (-.140, 1.112, .02), (.30, 1.080, .4)), GLASS), (((-.357, 1.530, .02), (-.70, 1.528, .4), (-1.053, 1.511, .02), (-1.009, 1.160, .02), (-.310, 1.121, .02)), TINT), (((-1.090, 1.504, .012), (-1.200, 1.494, .012), (-1.225, 1.172, .012), (-1.045, 1.163, .012)), TINT), (((-1.250, 1.490, .02), (-1.597, 1.452, .03), (-1.655, 1.365, .06), (-1.674, 1.300, .025), (-1.650, 1.268, .03), (-1.44, 1.210, .1), (-1.278, 1.175, .02)), TINT):
        pane(c, K, SIDE, outline(*P), part, rim=.004, where=high) if lod < 2 or part == GLASS or P[0][0] != -1.090 else None
    # windscreen, reaching far forward over a dark scuttle, and the rear window, which is black glass over the whole width of the tailgate
    K.area(TOP, outline((-.1, 1.549, 0), (.28, 1.532, .4), (.56, 1.486, .2), (.750, 1.428, .02), (.750, 1.25, .02), (.4, 1.30, 0), (-.1, 1.30, 0)), PLASTIC, where=lambda q: q[:, 1] > .95)
    pane(c, K, FRONT, outline((-.1, 1.090, 0), (.40, 1.078, .5), (.728, 1.052, .02), (.722, 1.166, .2), (.690, 1.330, .4), (.612, 1.545, .05), (.35, 1.575, .4), (-.1, 1.584, 0)), rim=.030, framepart=PLASTIC, where=lambda q: (q[:, 2] > .05) & (q[:, 2] < 1.6), deep=.05)
    K.area(BACK, outline((-.1, 1.062, 0), (.440, 1.062, .03), (.515, 1.086, .05), (.605, 1.113, .1), (0.717, 1.137, .015), (0.696, 1.279, .2), (0.668, 1.391, .1), (0.649, 1.455, .02), (.490, 1.483, .2), (-.1, 1.498, 0)), BLACK, where=lambda q: back(q) & (q[:, 1] > 1), face=.03)
    pane(c, K, BACK, outline((-.1, 1.115, 0), (.232, 1.118, .2), (.376, 1.132, .1), (.500, 1.180, .12), (.548, 1.262, .1), (.555, 1.390, .06), (.500, 1.458, .06), (.392, 1.476, .1), (-.1, 1.484, 0)), TINT, rim=.006, where=lambda q: back(q) & (q[:, 1] > 1), face=.05, deep=.05)
    # front lamps: a boomerang from the wing down to the bumper. Projector in a ring, a bright bracket round it, a ribbed dipped beam below
    hd = View(.50, .22, .84); hl = on(K, hd, (FRONT, .784, .926, .01), (FRONT, .709, .889, .1), (FRONT, .635, .848, .1), (FRONT, .574, .806, .06), (FRONT, .528, .747, .1), (FRONT, .497, .683, .1), (FRONT, .481, .607, .012), (FRONT, .569, .609, .06), (FRONT, .622, .623, .03), (FRONT, .648, .655, .05), (FRONT, .668, .686, .04), (SIDE, 2.123, .700, .04), (SIDE, 2.039, .716, .06), (SIDE, 1.893, .763, .1), (SIDE, 1.762, .848, .1), (SIDE, 1.704, .919, .008))
    if lod < 2: hollow(c, K, hd, hl, -hd.d * .055, BLACK, BRUSHED, LENS, rim=.005, rimpart=BLACK, face=.03, where=front)
    else: K.area(hd, hl, BOWL, face=.03, where=front)
    c.tube(path(K, [(FRONT, .618, .812), (FRONT, .690, .828), (FRONT, .752, .828), (FRONT, .782, .790), (FRONT, .768, .742)], -.014 if lod < 2 else .004), .0065, DRL, n=6, flat=.8, mirror=True)
    if lod < 2:
        ax = unit(A(.16, 0, 1)); o = K.ray(FRONT, .672, .766)[0] - A(0, 0, .058); c.lathe([(0, .040), (.026, .047), (.032, .051), (.030, .056), (.012, .058)], 32, CHROME, at=o, axis=ax, mirror=True); c.lathe([(.030, .047), (.012, .038), (.006, .030)], 28, BLACK, at=o, axis=ax, mirror=True); c.disc(o + ax * .010, ax, .036, BULB, seg=24, dome=.020, mirror=True)
        o = K.ray(FRONT, .572, .748)[0] - A(0, 0, .040); c.lathe([(0, .008), (.012, .022), (.014, .025)], 16, BOWL, at=o, axis=ax, mirror=True); c.disc(o + ax * .003, ax, .010, BLINK, seg=10, dome=.006, mirror=True)
        for i in range(4 if hi else 2): y = .634 + i * .013 * (1 if hi else 2.5); c.tube(path(K, [(FRONT, .505 + i * .003, y), (FRONT, .56, y + .002), (FRONT, .612, y + .010)], -.022), .0045, BOWL, n=5, mirror=True, flat=.7)
    # below them a black field with the fog lamp; a hook of the bumper reaches into it and its inner edge is a bright fold
    fd = View(.42, 0, .9); fld = on(K, fd, (FRONT, .640, .606, .01), (FRONT, .481, .597, .01), (FRONT, .512, .550, .05), (FRONT, .568, .479, .1), (FRONT, .627, .413, .1), (FRONT, .694, .366, .02), (FRONT, .769, .383, .02), (FRONT, .742, .455, .08), (FRONT, .680, .551, .05)); K.area(fd, fld, BLACK, face=.03, where=front, sink=.004)
    if lod < 2:
        hollow(c, K, fd, on(K, fd, *[(FRONT, .695 + .040 * math.cos(a), .428 + .040 * math.sin(a), 0) for a in np.arange(20) * math.pi / 10]), -fd.d * .035, BLACK, BLACK, LENS, on=(BLACK,), rim=.004, rimpart=CHROME, face=.03, where=front); o = K.ray(FRONT, .695, .428)[0] - fd.d * .032; c.lathe([(0, .010), (.012, .028), (.016, .033)], 18, BOWL, at=o, axis=fd.d, mirror=True); c.disc(o + fd.d * .003, fd.d, .010, BULB, seg=12, dome=.006, mirror=True)
        n = 9 if hi else 6; bez = lambda P, t: np.stack([np.interp(t, np.linspace(0, 1, len(P)), np.array(P)[:, k]) for k in (0, 1)], 1); t = np.linspace(0, 1, n)
        q, m = K.trace(FRONT, bez(((.462, .612), (.478, .580), (.505, .543), (.560, .470), (.620, .404), (.690, .352), (.752, .340)), t), .001); c.tube(q, np.interp(t, (0, .2, .8, 1), (.004, .011, .010, .002)), PAINT, n=8, mirror=True, up=m, flat=.7)
        q, m = K.trace(FRONT, bez(((.516, .571), (.575, .572), (.620, .555), (.648, .524), (.668, .486)), t), .001); c.tube(q, np.interp(t, (0, .3, .8, 1), (.003, .009, .008, .004)), PAINT, n=8, mirror=True, up=m, flat=.8)
    # grille: mesh under a winged chrome bar with the badge; a wide mouth with the same mesh, a ledge above it
    gr = outline((-.466, .802, .004), (-.298, .800, .3), (.298, .800, .3), (.466, .802, .004), (.419, .745, .08), (.362, .682, .08), (.280, .632, .1), (.159, .599, .2), (0, .587, .4), (-.159, .599, .2), (-.280, .632, .1), (-.362, .682, .08), (-.419, .745, .08)); hollow(c, K, FRONT, gr, (0, 0, -.055), PLASTIC, UNDER, face=.05, rim=.006, where=front)
    mo = outline((-.429, .474, .02), (0, .487, .5), (.429, .474, .02), (.470, .450, .03), (.560, .343, .015), (.361, .325, .3), (0, .307, .5), (-.361, .325, .3), (-.560, .343, .015), (-.470, .450, .03)); hollow(c, K, FRONT, mo, (0, 0, -.06), PLASTIC, UNDER, face=.05, rim=.005, where=front)
    X = np.array((-.462, -.44, -.40, -.33, -.26, -.17, -.09, 0, .09, .17, .26, .33, .40, .44, .462))[:: 1 if lod < 2 else 2]; ax_ = lambda P: lambda x: np.interp(abs(x), *np.array(P).T); strip(c, K, FRONT, X, ax_(((0, .782), (.10, .785), (.30, .796), (.462, .802))), ax_(((0, .734), (.093, .735), (.263, .753), (.403, .768), (.462, .800))), .010)
    strip(c, K, FRONT, X, ax_(((0, .714), (.093, .714), (.263, .732), (.403, .764), (.462, .801))), ax_(((0, .688), (.093, .692), (.262, .712), (.391, .742), (.434, .771), (.462, .799))), .008)
    if hi: grid(c, K, gr, .072, .036, .55, .012); grid(c, K, mo, .072, .040, .10, .012)
    if lod < 2:
        strip(c, K, FRONT, np.linspace(-.445, .445, 13), lambda x: .497 - .06 * x * x, lambda x: .474 - .06 * x * x, .010, PAINT); plate(c, .508, 2.352, False)
        b, n = K.ray(FRONT, 0, .735); badge(c, b + n * .012, n, (0, 1, 0), swallow(1.08), .008)
    # tail lamps from the flank into the tailgate, joined by a chrome bar
    rd = View(.68, 0, -.73); tl = on(K, rd, (BACK, .745, 1.118, .01), (BACK, .605, 1.098, .15), (BACK, .520, 1.070, .1), (BACK, .464, 1.032, .05), (BACK, .424, 1.010, .05), (BACK, .358, .997, .006), (BACK, .410, .957, .04), (BACK, .458, .944, .04), (BACK, .599, .941, .1), (SIDE, -2.140, .938, .1), (SIDE, -1.838, .940, .02), (SIDE, -1.795, .962, .03), (SIDE, -1.747, 1.022, .008), (SIDE, -1.930, 1.114, .03)); K.area(rd, tl, REDLENS, rim=.004, rimpart=BLACK, face=.02, where=back)
    for P, part in (((( BACK, .420, .994), (BACK, .500, 1.002), (BACK, .590, 1.002), (BACK, .590, .962), (BACK, .455, .962)), REVERSE), (((BACK, .614, 1.002), (BACK, .700, 1.002), (SIDE, -2.02, 1.002), (SIDE, -2.03, .962), (BACK, .700, .962), (BACK, .614, .962)), BLINK), (((BACK, .614, 1.052), (BACK, .725, 1.052), (BACK, .725, 1.018), (BACK, .614, 1.018)), BRAKE), (((BACK, .614, 1.082), (BACK, .725, 1.092), (SIDE, -1.80, 1.026), (SIDE, -1.84, 1.018), (BACK, .725, 1.070), (BACK, .614, 1.064)), TAIL), (((BACK, .490, 1.040), (BACK, .590, 1.074), (BACK, .590, 1.056), (BACK, .510, 1.022)), TAIL)):
        if lod < 2 or part in (TAIL, BRAKE): K.area(rd, on(K, rd, *[(*p, .005) for p in P]), part, on=(REDLENS,), face=.02, where=back)
    strip(c, K, BACK, np.linspace(-.462, .462, (17, 9, 3)[lod]), lambda x: 1.044 - .006 * ss(.23, .46, abs(x)), lambda x: .997 + .010 * abs(x) / .43 + .028 * ss(.425, .462, abs(x)), .010)
    if lod < 2: b, n = K.ray(BACK, 0, 1.022); badge(c, b + n * .010, n, (0, 1, 0), swallow(1.08), .008)
    # tailgate with the plate in a hollow; the bumper with reflectors, a dark insert and one oval exhaust on the left
    hollow(c, K, BACK, outline((-.390, .878, .008), (.390, .878, .008), (.332, .786, .1), (.263, .712, .08), (.178, .692, .1), (-.178, .692, .1), (-.263, .712, .08), (-.332, .786, .1)), (0, 0, .024), PAINT, PAINT, where=back, face=.05)
    K.area(BACK, outline((.757, .483, .008), (.667, .493, .05), (.612, .480, .02), (.598, .456, .01), (.601, .441, .008), (.699, .446, .05), (.742, .458, .02)), REDLENS, rim=.003, rimpart=BLACK, face=.02, where=back)
    val = line_(((0, .417), (.30, .413), (.44, .404), (.52, .385), (.575, .335), (.60, .26), (.9, .26))); K.area(BACK, lambda p: p[..., 1] - val(np.abs(p[..., 0])), PLASTIC, where=lambda q: back(q) & (q[:, 1] < .5), face=-.4)
    a = np.linspace(0, 2 * math.pi, (28, 16, 10)[lod] + 1)[:-1]; ring = lambda s, k: np.stack([-.500 + np.cos(a) * (.056 - k), .336 + np.sin(a) * (.034 - k), 0 * a + s], 1); e = K.ray(BACK, .5, .345)[0][2]
    c.loft([ring(e + .16, 0), ring(e - .022, 0), ring(e - .027, .002), ring(e - .025, .006), ring(e + .12, .007)], CHROME, caps=False); c.loft([ring(e + .05, .004), ring(e + .051, .005)], UNDER)
    if lod < 2: plate(c, .781, K.ray(BACK, 0, .781)[0][2] - .002)
    # gaps, handles, repeaters, fuel flap
    if lod < 2:
        g = (.0045, .008)[lod]; low = lambda q: high(q) & (q[:, 1] < 1.19)
        K.groove(SIDE, outline((.850, 1.10, 0), (.855, 1.005, 0), (.893, .885, .1), (.907, .791, .2), (.899, .657, .2), (.881, .495, .3), (.856, .331, .1), (.843, .262, .02), (-.516, .274, .3), (-.769, .304, .1), (-.876, .361, .1), (-1.053, .605, .5), (-1.203, .857, .4), (-1.273, 1.020, .1), (-1.278, 1.30, 0)), g, on=all_(CHROME), where=low)
        jB = line_(((.20, -.157), (.377, -.158), (.657, -.152), (.802, -.160), (1.093, -.200), (1.541, -.284), (1.70, -.31))); K.groove(SIDE, lambda p: p[..., 2] - jB(p[..., 1]), g, on=all_(BLACK, CHROME), where=lambda q: high(q) & (q[:, 1] > .268) & (q[:, 1] < 1.548) & (np.abs(q[:, 2] + .2) < .2))
        for P, w in ((((.560, 1.690), (.581, 1.698), (.756, 1.892), (.80, 1.94)), lambda q: high(q) & (q[:, 2] > 1.6) & (q[:, 1] < .80) & (q[:, 1] > .55)), (((.60, -1.55), (.694, -1.614), (.819, -1.725), (.945, -1.803)), lambda q: high(q) & (q[:, 2] < -1.5) & (q[:, 1] < .95) & (q[:, 1] > .60))): f = spl(*P); K.groove(SIDE, lambda p, f=f: p[..., 2] - f(p[..., 1]), g, on=all_(), where=w)
        K.groove(TOP, outline((-.1, 2.180, 0), (.244, 2.186, .3), (.450, 2.158, .1), (.560, 2.108, .05), (.623, 2.030, .1), (.697, 1.910, .2), (.772, 1.760, .1), (.812, 1.690, .05), (.830, 1.563, .1), (.836, 1.416, .01), (.56, 1.490, .2), (.28, 1.536, .4), (-.1, 1.553, 0)), g, where=lambda q: (q[:, 1] > .7) & (q[:, 2] > 1.35), face=.1)
        K.groove(BACK, outline((-.1, 1.30, 0), (.604, 1.30, 0), (.604, 1.098, 0), (.599, .940, .1), (.596, .756, .3), (.583, .649, .05), (.557, .604, .04), (.502, .580, .05), (.241, .569, .3), (-.1, .566, 0)), g, on=all_(REDLENS, REVERSE, BLINK, BRAKE, TAIL), where=lambda q: back(q) & (q[:, 1] < 1.108), face=.03)
        for m in ((.014, .893), (-1.050, .969)): m = A(*m); hollow(c, K, SIDE, oval(m + (0, .008), .068, .030, p=2.4), (-.020, 0, 0), PAINT, PAINT, face=.1); bar(c, K, SIDE, m - (.112, .002), m + (.112, .002), .0150, PAINT, 9, .008, flat=.7, seg=10)
        K.area(SIDE, outline((1.038, .805, .004), (1.009, .820, .01), (.929, .824, .006), (.933, .791, .006), (1.009, .784, .01)), BLINK, rim=.003, rimpart=CHROME, where=high)
        if hi: K.groove(SIDE, oval((-1.607, .907), .092, .088, p=2.4), .004, .005, where=lambda q: q[:, 0] > .5)
    for F, part in ((lambda p: np.maximum(p[..., 1] - .238, np.abs(p[..., 2]) - 1.2), PLASTIC), (lambda p: p[..., 1] - body.bottom(p[..., 2]) - .018, UNDER)): w = np.isin(K.part, all_(PLASTIC)) & (K.mids()[:, 1] < .4); K.cut(F, w); K.part[K.inside(F) & np.isin(K.part, all_(PLASTIC))] = part
    wells(c, K, body)
    # lip under the front bumper, its ends turned up before the wheels
    xs = np.linspace(-.80, .80, (31, 15, 7)[lod]); f = lambda x: 2.285 - body.sweepF(abs(x)); y0 = lambda x: .270 - .034 * ss(.30, .64, abs(x)) + .008 * ss(.68, .80, abs(x)); y1 = lambda x: .202 - .038 * ss(.2, .7, abs(x)) + .022 * ss(.70, .80, abs(x)); c.loft([[(x, y0(x), f(x) - .10), (x, y0(x), f(x) - .002), (x, y0(x) - .014, f(x) + .006), (x, y1(x) + .012, f(x) - .020), (x, y1(x), f(x) - .034), (x, y1(x), f(x) - .13)] for x in xs], PLASTIC, (1.5, 1.5, 1.5))
    # rails, roof-edge spoiler with the third brake light, aerial
    s_ = np.linspace(.12, -1.70, (17, 9, 4)[lod]); t = np.linspace(0, 1, len(s_)); q, n = K.trace(TOP, np.stack([.590 - .045 * ss(-.7, -1.7, s_) - .015 * ss(-.2, .12, s_), s_], 1)); q[:, 1] += .015 * np.minimum(1, np.minimum(t, 1 - t) * 9) - .004; c.tube(q, .0105, BRUSHED, (.62, .62, .63), n=8, mirror=True, up=(0, 1, 0), flat=1.1)
    R_ = []
    for x in np.linspace(-.615, .615, (23, 11, 5)[lod]): e = ss(.44, .615, abs(x)); y0 = K.ray(TOP, abs(x), -1.70)[0][1]; y1 = 1.548 - .10 * x * x - .030 * e; tip = -1.962 + .070 * (x / .615) ** 2; R_.append([(x, y0 - .02, -1.69), (x, y0 + .0005, -1.70), (x, y0 * .5 + y1 * .5 + .006, -1.83), (x, y1 + .004, tip + .025), (x, y1 - .004, tip), (x, y1 - .040 + .022 * e, tip + .010), (x, y1 - .052 + .020 * e, tip + .04), (x, y1 - .075 + .020 * e, -1.84)])
    c.loft(R_, PAINT); c.box((0, 1.522, -1.960), (.215, .011, .006), BRAKE)
    if lod < 2: r_ = float(body.roof(-1.55)); c.loft([[(w, r_ - .012, s0), (w * .25, r_ + h, s1), (-w * .25, r_ + h, s1), (-w, r_ - .012, s0)] for w, h, s0, s1 in ((.004, 0, -1.455, -1.455), (.022, .016, -1.49, -1.515), (.024, .036, -1.545, -1.585), (.010, .046, -1.600, -1.622))], BLACK); lining(c, K, 1.00, col=LINING)
    k0 = len(c.P); inside(c, C, T, K, body); row3(c) if lod < 2 else None; tuck(c, body, k0)
    door_mirror(c, (.955, 1.115, .615), (.095, .082, .115), (.868, .955, .640), C.eye, PAINT, BLACK, sharp=.72)
    if hi: overhead(c, body, .16, .36)
    if lod < 2:
        for sg in (1, -1): q, n = K.trace(FRONT, [(sg * x, y) for x, y in ((.645, 1.068), (.50, 1.092), (.27, 1.112), (.03, 1.122))], .014); c.tube(q + (0, .008 * (sg < 0), 0), [.010, .008, .007, .006], WIPER, n=6)
        q, n = K.trace(BACK, [(0, 1.102), (.10, 1.106), (.232, 1.106), (.440, 1.088)], .016); c.tube(q * (-1, 1, 1), [.013, .009, .008, .005], WIPER, n=6); b, n = K.ray(BACK, 0, 1.100); c.lathe([(-.01, .022), (.012, .020), (.020, .012), (.021, .0001)], 16, PLASTIC, at=b, axis=n)
    done(c, K, ((.0005, .22, .08), (.0022, .35, .22), (.009, .7, .5))[lod]); return c
def row3(c): # two folding seats at the very back: only their upper halves show behind the dark glass
    c.inside = True
    for sg in (1, -1): c.box((sg * .30, 1.03, -1.86), (.215, .19, .045), CLOTH, T.insertcol, r=.03, axes=[(1, 0, 0), (0, .97, -.24), (0, .24, .97)]); c.box((sg * .30, 1.275, -1.915), (.115, .055, .035), LEATHER, T.hide, r=.025, axes=[(1, 0, 0), (0, .97, -.24), (0, .24, .97)])
    c.inside = False
NAME = 'tsubame'
def rim(lod, rear=False): # seven broad spokes that open towards the rim, one of them pointing down
    c = wheel(lod, R, .218, .225, 0, cap=swallow(.55), col=(.60, .60, .61), disc=.150, dish=.012); X = .225 / 2 - .022
    for i in range(7): a = math.pi + i * 2 * math.pi / 7; spoke(c, X, [(q, a, w, x) for q, w, x in ((.046, .046, -.012), (.085, .074, -.009), (.125, .078, -.005), (.170, .096, -.001), (.214, .128, .002))][:: 1 if lod < 1 else 2], ((.62, .62, .63), (.52, .52, .53)))
    return c
def brake(rear=False): return caliper(0, .150, (.28, .28, .29))
