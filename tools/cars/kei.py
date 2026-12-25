# KOBAKO ("small box"): a tall kei car with sliding rear doors.
from kit import *
from cabin import *
from v10 import lighter
WB = 1.13, 1.13; R = .282; TRACK = .640, .640; colour = (.42, .55, .50)
body = Body(wbF=WB[0], wbR=WB[1], R=R, arch=.308, yw=.55, up=.16, low=.16, crown=.10, lip=.010, x0=.30, x1=.62,
    bonnet=spl((-1.7, .95), (.9, .96), (1.12, .972), (1.30, .955), (1.45, .925), (1.58, .885), (1.70, .82)), wing=spl((-1.7, .95), (.9, .96), (1.12, .965), (1.30, .945), (1.45, .910), (1.58, .865), (1.70, .80)),
    wide=spl((-1.7, .728), (-1.4, .735), (1.1, .735), (1.4, .732), (1.7, .722)), bottom=spl((-1.7, .23), (-1.45, .185), (-1.1, .178), (0, .176), (1.1, .176), (1.4, .177), (1.7, .19)),
    nose=spl((.1, 1.655), (.28, 1.690), (.45, 1.697), (.60, 1.682), (.75, 1.672), (.88, 1.655), (1.0, 1.63)), tail=spl((.1, -1.655), (.28, -1.690), (.50, -1.697), (.62, -1.680), (.95, -1.678), (1.1, -1.675)),
    sweepF=spl((0, 0), (.30, .012), (.48, .045), (.60, .105), (.68, .190), (.74, .30)), sweepR=spl((0, 0), (.35, .008), (.55, .030), (.66, .085), (.74, .19)),
    roof=spl((-1.70, 1.655), (-1.5, 1.690), (-1.1, 1.712), (-.5, 1.720), (0, 1.716), (.25, 1.698), (.40, 1.665), (.52, 1.603), (.64, 1.500), (.80, 1.335), (.96, 1.165), (1.12, .985), (1.26, .82)),
    cab=spl((-1.7, .705), (-1.4, .718), (.3, .720), (.8, .715), (1.2, .69)), belt=.95, lean=.10, lean2=.10, rcrown=.05, cabf=1.27, cabe=-1.75, cabr=spl((.8, -1.672), (1.1, -1.668), (1.45, -1.640), (1.6, -1.610), (1.75, -1.57)), kside=.075, kend=.05, kbot=.05, kroof=.105, kcab=.035)
box_ = (0, .08, -1.8), (.80, 1.80, 1.8)
C = Cabin(.33, -.01, .58, -.14, 1.235, 1.00, .605, .975, .61, .95, -1.50, .490, .845, .285, mirror=(0, .125, .50))
CREAM = (.36, .33, .285); T = style(hide=CREAM, insert=CLOTH, insertcol=(.20, .19, .175), trim=SOFT, trimcol=(.17, .24, .22), stitch=(.62, .56, .46), accent=(.30, .40, .37), dials='screen', dialcol=(.95, .98, 1), screen=(.125, .062), vents='square', seat='lounge', gear='knob', toggles=False, rear=True, console=-.10, carpet=(.050, .046, .040), metal=(.62, .62, .62))
def lid(k=1): # a small box with its lid ajar
    o = A((-.030, -.024), (.030, -.024), (.030, .012), (-.030, .012)) * k; i = A((-.022, -.016), (.022, -.016), (.022, .005), (-.022, .005)) * k; u = A((-.033, .017), (.031, .030), (.0295, .0375), (-.0345, .0245)) * k; return [(o, CHROME, (1, 1, 1)), (i, ENAMEL, (.03, .16, .14)), (u, CHROME, (1, 1, 1))]
def make(lod):
    c = Car(lod); pane_ = GLASS if lod < 2 else TINT # from afar the windows are dark, as there is no cabin behind them
    K = Skin(body, (-.80, *box_[0][1:]), box_[1], (.055, .075, .12)[lod], fine=(.034, .07, .13)[lod]); hi = lod == 0; K.adapt((.0014, .0040, .010)[lod], (.022, .04, .09)[lod], (.22, .32, .6)[lod], lambda p: (p[:, 1] > .24) & (np.minimum(np.hypot(p[:, 2] - WB[0], p[:, 1] - R), np.hypot(p[:, 2] + WB[1], p[:, 1] - R)) > .28)); w8 = lambda q: q[:, 1] > .9
    # glass: one dark band round the car, the pillars behind it
    dlo = outline((.945, .992, .03), (.560, 1.500, .12), (.40, 1.545, .10), (-1.42, 1.545, .07), (-1.500, 1.45, .10), (-1.535, .992, .05)); side = pane(c, K, SIDE, dlo, pane_, rim=.014, frame=.010, where=w8, deep=.04)
    for a, w, lean in ((-.030, .048, .02), (-1.000, .040, .05)): f = lambda p: np.abs(p[..., 2] - a - lean * (p[..., 1] - 1.2)) - w; lod == 2 and K.near(lambda p: np.where(w8(p), f(p), 9), .10); K.cut(f, K.part == side); K.part[(K.part == side) & K.inside(f)] = BLACK
    K.area(FRONT, outline((-.1, .966, 0), (.655, .966, .03), (.625, 1.10, .2), (.560, 1.585, .08), (-.1, 1.625, 0)), BLACK, where=lambda q: q[:, 2] > .2, face=.1); pane(c, K, FRONT, outline((-.1, 1.010, 0), (.615, 1.010, .04), (.590, 1.12, .2), (.525, 1.550, .07), (-.1, 1.592, 0)), pane_, rim=.003, where=lambda q: q[:, 2] > .2, face=.1, deep=.04)
    pane(c, K, BACK, outline((-.1, 1.055, 0), (.600, 1.055, .06), (.560, 1.500, .07), (-.1, 1.525, 0)), pane_, rim=.032, frame=.008, where=lambda q: q[:, 2] < -1.3, deep=.04)
    # face: round eyes in soft squares, joined by a dark band
    fr = lambda q: q[:, 2] > 1.2; K.area(FRONT, outline((-.1, .700, 0), (.40, .700, .01), (.40, .775, .01), (-.1, .775, 0)), BLACK, where=fr); lens = oval((.525, .738), .128, .098, 0, 3.2, 44)
    if lod == 2: K.area(FRONT, lens, BLACK, where=fr, face=.08); K.area(FRONT, oval((.525, .738), .076, .076, n=14), DRL, on=(BLACK,), where=fr, face=.08)
    else: hollow(c, K, FRONT, lens, (0, 0, -.060), BLACK, BLACK, LENS, rim=.007, rimpart=BLACK, where=fr, face=.08)
    if lod < 2:
        ax = unit(A(.22, 0, 1)); o = K.ray(FRONT, .525, .738)[0] - ax * .050; c.lathe([(.022, .060), (.030, .066), (.036, .070), (.030, .074), (.022, .076)], 34, DRL, at=o, axis=ax, mirror=True); c.lathe([(0, .030), (.020, .042), (.026, .044), (.026, .038), (.008, .022)], 24, BOWL, at=o, axis=ax, mirror=True); c.disc(o + ax * .010, ax, .030, BULB, seg=20, dome=.014, mirror=True)
        q, n = K.trace(FRONT, [(x, .738) for x in np.linspace(-.375, .375, 13)], .004); c.tube(q, .0075, CHROME, n=6, up=n, flat=.6)
    hollow(c, K, FRONT, outline((-.42, .405, .03), (.42, .405, .03), (.46, .250, .03), (-.46, .250, .03)), (0, 0, -.07), PLASTIC, HONEY, where=fr)
    if lod < 2:
        for y in (.290, .330, .370): c.tube([(-.44, y, 1.655), (0, y, 1.680), (.44, y, 1.655)], .007, PLASTIC, n=6)
        plate(c, .505, K.ray(FRONT, 0, .505)[0][2] + .012, False)
    hollow(c, K, FRONT, oval((.565, .375), .050, .050), (0, 0, -.030), PLASTIC, BLACK, LENS, rim=.008, rimpart=PLASTIC, where=fr, face=.08)
    if hi: ax = unit(A(.3, 0, 1)); o = K.ray(FRONT, .565, .375)[0] - ax * .026; c.lathe([(0, .012), (.014, .030), (.016, .034)], 18, BOWL, at=o, axis=ax, mirror=True); c.disc(o + ax * .004, ax, .012, BLINK, seg=12, dome=.006, mirror=True)
    # back: upright lamps at the corners, a hatch that opens down to the bumper
    bk = lambda q: q[:, 2] < -1.2; tl = outline((.615, 1.010, .02), (.80, 1.020, .02), (.80, .700, .02), (.600, .700, .03)); edge = lambda p: p[..., 2] + 1.555; K.near(edge, .03); K.cut(edge, (K.mids()[:, 1] > .66) & (K.mids()[:, 1] < 1.05)); K.area(BACK, tl, REDLENS, rim=.007, rimpart=BLACK, where=lambda q: (q[:, 2] < -1.555) & (q[:, 1] < 1.03), face=.0); on = (REDLENS,)
    if lod < 2:
        K.area(BACK, outline((.628, .990, .008), (.668, .990, .008), (.668, .800, .008), (.622, .800, .008)), BRAKE, on=on, where=bk, face=.04); K.area(BACK, outline((.618, .785, .008), (.668, .785, .008), (.668, .755, .008), (.617, .755, .008)), BLINK, on=on, where=bk, face=.04); K.area(BACK, outline((.616, .744, .006), (.668, .744, .006), (.668, .718, .006), (.616, .718, .006)), REVERSE, on=on, where=bk, face=.04)
    K.area(BACK, outline((.676, .995, .006), (.690, .995, .006), (.690, .715, .006), (.676, .715, .006)), TAIL, on=on, where=bk, face=.04); K.area(BACK, outline((-.1, 1.598, 0), (.13, 1.598, .004), (.13, 1.610, .004), (-.1, 1.610, 0)), BRAKE, where=bk, face=.05)
    hollow(c, K, BACK, outline((-.215, .905, .02), (.215, .905, .02), (.215, .700, .02), (-.215, .700, .02)), (0, 0, .020), PLASTIC, PLASTIC, where=bk); K.area(BACK, outline((.42, .395, .008), (.60, .395, .008), (.60, .365, .008), (.42, .365, .008)), REDLENS, rim=.004, rimpart=BLACK, where=bk)
    if lod < 2:
        plate(c, .795, K.ray(BACK, 0, .795)[0][2] - .010); c.box((0, .912, K.ray(BACK, 0, .91)[0][2] - .004), (.225, .011, .010), CHROME)
        p, n = K.ray(BACK, 0, 1.075); c.lathe([(-.01, .020), (.014, .018), (.020, .010), (.020, .0001)], 14, PLASTIC, at=p, axis=n); q, n = K.trace(BACK, [(0, 1.075), (.12, 1.082), (.26, 1.100), (.38, 1.120)], .018); c.tube(q, [.009, .008, .006, .006], WIPER, n=6)
        c.tube([(.18, 1.695, -1.40), (.18, 1.742, -1.445), (.18, 1.752, -1.49)], [.018, .010, .003], PLASTIC, n=8)
    # doors, bonnet, hatch, rail, fuel flap
    if lod < 2:
        g = (.0045, .008)[lod]; low = lambda q: (q[:, 1] < 1.62) & (np.abs(q[:, 2]) < 1.6); K.groove(SIDE, outline((.985, .955, .02), (.800, .930, .05), (.785, .30, .05), (.74, .262, .03), (-.028, .262, .01), (-.028, 1.63, 0), (.50, 1.63, 0), (.600, 1.50, 0)), g, where=lambda q: (q[:, 1] < .982))
        K.groove(SIDE, outline((-.028, .262, .01), (-.74, .262, .03), (-.80, .42, .10), (-.985, .64, .10), (-1.000, .98, 0), (-1.02, 1.63, 0), (-.028, 1.63, 0)), g, where=lambda q: (q[:, 1] < .982) & (q[:, 2] < -.05))
        K.area(SIDE, outline((-1.012, .902, .004), (-1.600, .902, .004), (-1.600, .886, .004), (-1.012, .886, .004)), PLASTIC, sink=.008)
        K.groove(TOP, outline((-.2, 1.590, 0), (.40, 1.570, .06), (.60, 1.43, .12), (.665, 1.13, .02), (.665, 1.0, 0), (-.2, 1.0, 0)), g, where=lambda q: (q[:, 1] < .99) & (q[:, 2] > 1.05), face=.12)
        K.groove(BACK, outline((-.1, 1.66, 0), (.592, 1.66, 0), (.592, .470, .03), (-.1, .455, 0)), g, where=lambda q: (q[:, 2] < -1.4) & (q[:, 1] < 1.62), face=.05)
        for s in (.165, -.165): K.area(SIDE, oval((s, .872), .072, .030, 0, 2.6, 28), BLACK, sink=.012); bar(c, K, SIDE, (s - .095, .876), (s + .095, .876), .0105, PAINT, 7, .012, flat=.7, seg=8)
        if hi: K.groove(SIDE, outline((-1.36, .80, .02), (-1.22, .80, .02), (-1.22, .68, .02), (-1.36, .68, .02)), .004, .005, where=lambda q: q[:, 0] < 0)
    # dark sills and bumper feet
    sill = lambda p: p[..., 1] - .225; K.cut(sill, np.ones(len(K.T), bool)); K.part[K.inside(sill) & (K.part == PAINT)] = PLASTIC
    wells(c, K, body)
    if lod < 2: shell(c, K, .955, col=(.42, .40, .36))
    cabin(c, C, T, K)
    if hi: details(c)
    door_mirror(c, (.812, 1.075, .800), (.082, .078, .070), (.690, .985, .800), C.eye, glass=(.84, .82))
    lighter(c, (.0030, .007, .01)[lod], (.40, .65, .9)[lod])
    if lod < 2:
        for a, b, e in ((.10, .56, .05), (-.52, -.06, .05)): q, n = K.trace(FRONT, [(a + (b - a) * k, .985 + e * k) for k in np.linspace(0, 1, 6)], .013); c.tube(q, .0065, WIPER, n=5)
        b, n = K.ray(FRONT, 0, .742); badge(c, b + n * .004, n, (0, 1, 0), lid(1.15)); b, n = K.ray(BACK, 0, .975); badge(c, b, n, (0, 1, 0), lid(.95))
    K.finish(c, (.0022, .0055, .018)[lod], (.45, .7, 1)[lod], (.25, .42, .65)[lod]); return c
def details(c): # instruments on top of the dashboard, read over the wheel, an open tray below, a cup holder, sun visors, handles over the doors
    c.inside = True; c.box((0, C.dashY - .345, C.dashR + .13), (C.width - .02, .010, .12), SOFT, T.trimcol, r=.006); c.box((0, C.dashY - .322, C.dashR + .010), (C.width - .02, .016, .006), SOFT, T.trimcol, r=.005)
    n = unit(A(0, .16, -1)); v = unit(A(0, 1, .16)); o = A(C.x, C.dashY + .058, C.dashR + .075); c.box(o - n * .022 - v * .006, (.148, .062, .021), SOFT, T.trimcol, r=.016, axes=[(1, 0, 0), v, n])
    i = next(i for i, m in enumerate(c.M) if (m & 63 == DIALS2 & 63).all()); a = A(C.x, C.dashY - .072, C.dashR) # the cabin's own display moves up into it, with its case
    for k in (i - 1, i): c.P[k] = o + (c.P[k] - a) * (.776, .67, 1)
    for sg in (1, -1):
        c.lathe([(-.035, .036), (.004, .038), (.006, .041), (.002, .044)], 20, BRUSHED, T.metal, (sg * .050, .435, .30), (0, 1, 0)); c.box((sg * .30, 1.585, .43), (.155, .010, .072), HEAD, (.36, .34, .30), r=.008, axes=[(1, 0, 0), (0, .90, .44), (0, -.44, .90)])
        c.tube([(sg * .585, 1.585, .10), (sg * .560, 1.555, .07), (sg * .560, 1.555, -.07), (sg * .585, 1.585, -.10)], .009, PLASTIC, (1, 1, 1), n=8)
    c.inside = False
NAME = 'kobako'
def rim(lod, rear=False): return wheel(lod, R, .196, .165, 8, False, cap=lid(.62), width=(.030, .024), disc=.130, dish=.012, col=(.55, .55, .57), bolts=4)
def brake(rear=False): return caliper(0, .130, (.20, .20, .21))
