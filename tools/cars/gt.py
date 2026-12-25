# KUROGANE GT: rear-engined coupe with round lamps.
from kit import *
from cabin import *
S = Sheet(.0043, 527, 421, (.0044, 1294.5, 413), (.00425, 1291.5, 878)); WB = 1.23, 1.23; R = .368; TRACK = .775, .785; colour = (.10, .11, .125)
body = Body(wbF=WB[0], wbR=WB[1], R=R, arch=.408, yw=.56, up=.62, low=.22, crown=.03,
    bonnet=spl((-2.1, .925), (-1.95, .938), (-1.8, .936), (-1.6, .918), (-1.2, .90), (-.6, .93), (.2, .94), (.8, .925), (1.1, .872), (1.4, .800), (1.7, .705), (1.95, .605), (2.15, .50)),
    wing=spl((-2.1, .76), (-1.9, .845), (-1.6, .925), (-1.2, .965), (-.8, .955), (-.3, .955), (.4, .96), (.9, .955), (1.25, .945), (1.5, .918), (1.68, .872), (1.82, .785), (1.95, .665), (2.1, .54)), x0=.38, x1=.66,
    wide=spl((-2.1, .86), (-1.6, .905), (-1.35, .925), (-1.1, .932), (-.85, .912), (-.6, .868), (-.3, .856), (.5, .856), (.8, .868), (1.1, .893), (1.35, .893), (1.6, .872), (2.1, .82)),
    bottom=spl((-2.1, .30), (-1.7, .18), (-1.2, .137), (1.4, .133), (2.0, .16), (2.15, .175)), nose=spl((.1, 2.105), (.3, 2.10), (.5, 2.125), (.7, 2.10), (.9, 2.05)), tail=spl((.2, -2.04), (.35, -2.10), (.55, -2.105), (.72, -2.07), (.9, -1.985)),
    sweepF=spl((0, 0), (.2, .010), (.35, .035), (.50, .090), (.60, .148), (.70, .235), (.78, .335), (.86, .47), (.95, .66)), sweepR=spl((0, 0), (.25, .015), (.45, .065), (.58, .135), (.68, .235), (.78, .385), (.88, .56), (.95, .70)),
    roof=spl((-2.0, .74), (-1.88, .85), (-1.7, .96), (-1.4, 1.092), (-1.1, 1.198), (-.8, 1.287), (-.5, 1.343), (-.2, 1.361), (.02, 1.345), (.2, 1.285), (.4, 1.185), (.6, 1.074), (.8, .945), (1.0, .80)),
    cab=spl((-2.0, .56), (-1.6, .635), (-1.1, .705), (-.5, .742), (.3, .745), (.9, .72)), belt=.95, lean=.46, lean2=.35, rcrown=.13, cabf=1.0, cabe=-1.9, kroof=.13, kcab=.07, kside=.13)
box_ = (0, .08, -2.2), (1.02, 1.42, 2.2)
C = Cabin(.35, -.34, .35, -.47, 1.055, .80, .29, .885, .655, .925, -1.05, .175, .742, .185, shelf=(1.075, -1.42)); T = style(dials='round', stitch=(.50, .46, .38), seat='sport')
def shield(k=1): # five-sided shield in gold with a black field and a gold wave
    o = A((-.024, .030), (0, .034), (.024, .030), (.026, .004), (.016, -.020), (0, -.036), (-.016, -.020), (-.026, .004))[::-1] * k; w = A((-.014, .012), (-.004, .004), (.004, .010), (.014, .002), (.014, -.006), (.004, .002), (-.004, -.004), (-.014, .004))[::-1] * k; return [(o, ENAMEL, (.62, .42, .14)), (o * .84, ENAMEL, (.02, .02, .022)), (w, ENAMEL, (.70, .48, .16))]
def make(lod):
    c = Car(lod); K = Skin(body, (-1.05, *box_[0][1:]), box_[1], (.050, .070, .12)[lod], fine=(.028, .06, .12)[lod]); hi = lod == 0; K.adapt((.0006, .003, .010)[lod], (.016, .04, .09)[lod], (.14, .30, .6)[lod], lambda p: (p[:, 1] > .2) & (np.minimum(np.hypot(p[:, 2] - WB[0], p[:, 1] - R), np.hypot(p[:, 2] + WB[1], p[:, 1] - R)) > .37))
    door = S.side((399, 208, .02), (652, 200, .05), (662, 240, .08), (645, 302, .12), (604, 341, .06), (373, 357, .05), (369, 250, .10))
    # windows
    dlo = S.side((412, 206, .02), (447, 170, .05), (502, 130, .08), (560, 121, .1), (650, 132, .2), (735, 157, .15), (792, 182, .02), (770, 191, .06), (640, 199, .3)); pil = lambda p: np.abs(p[..., 2] - (527 - 652) * .0043 + (p[..., 1] - 1.0) * .10) - .030
    glass = pane(c, K, SIDE, dlo, rim=.016, frame=.010); K.cut(pil, K.part == glass); K.part[(K.part == glass) & K.inside(pil)] = BLACK
    pane(c, K, FRONT, outline((-.70, .925, .03), (-.555, 1.262, .07), (0, 1.300, .5), (.555, 1.262, .07), (.70, .925, .03), (0, .895, .6)), rim=.035, where=lambda q: (q[:, 2] > .0) & (q[:, 2] < 1.0))
    pane(c, K, BACK, outline((-.56, 1.055, .06), (-.455, 1.275, .07), (.455, 1.275, .07), (.56, 1.055, .06)), rim=.030, where=lambda q: (q[:, 2] < -.6) & (q[:, 2] > -1.8), face=.05)
    grille = outline((-.50, -1.82, .05), (.50, -1.82, .05), (.52, -1.52, .04), (-.52, -1.52, .04)); hollow(c, K, TOP, grille, (0, -.03, 0), PLASTIC, HONEY, where=lambda q: q[:, 1] > .8)
    if hi:
        for i in range(-8, 9): q, n = K.trace(TOP, [(i * .056, s) for s in np.linspace(-1.525, -1.815, 7)], .001); c.tube(q, .0055, CHROME, n=5, up=n, flat=.8)
    # lamps
    hd = View(.30, .42, .85); a, b = hd.flat(K.ray(FRONT, .688, .742)[0][None])[0]; lens = oval((a, b), .114, .122); hollow(c, K, hd, lens, -hd.d * .07, BLACK, BLACK, LENS, rim=.008, rimpart=BLACK, face=.1); lp = K.ray(hd, a, b)[0]
    if lod < 2:
        back = lp - hd.d * .055
        for i in range(4): t = math.pi / 4 + i * math.pi / 2; o = back + hd.u * math.cos(t) * .052 + hd.v * math.sin(t) * .056; c.disc(o + hd.d * .012, hd.d, .019, BULB, seg=16, dome=.006, mirror=True); c.lathe([(0, .034), (.022, .035), (.024, .032), (.006, .020)], 18, BOWL, at=o, axis=hd.d, mirror=True)
        c.lathe([(0, .030), (.016, .028), (.020, .022), (.020, .0001)], 18, CHROME, at=back, axis=hd.d, mirror=True); c.lathe([(.004, .108), (.012, .112), (.012, .104), (.0, .100)], 36, DRL if False else BOWL, at=back - hd.d * .004, axis=hd.d, mirror=True)
    tl = outline((-.1, .706, 0), (.70, .706, .01), (.825, .690, .02), (.825, .780, .03), (.70, .760, .02), (-.1, .752, 0)); K.area(BACK, tl, BLACK, sink=.004, where=lambda q: q[:, 2] < -1.2, face=.05); K.area(BACK, outline((-.1, .727, 0), (.775, .727, .005), (.80, .740, .005), (-.1, .739, 0)), TAIL, on=(BLACK,), where=lambda q: q[:, 2] < -1.2, face=.05)
    if hi: K.area(BACK, outline((.56, .710, .003), (.80, .704, .003), (.79, .719, .003), (.56, .721, .003)), BRAKE, on=(BLACK,), face=.05, where=lambda q: q[:, 2] < -1.2); K.area(BACK, outline((.62, .745, .003), (.78, .757, .003), (.77, .768, .003), (.62, .753, .003)), BLINK, on=(BLACK,), face=.05, where=lambda q: q[:, 2] < -1.2)
    # front end
    for P, d in ((S.front((1240, 325, .02), (1350, 325, .02), (1353, 366, .02), (1237, 366, .02)), .10),): hollow(c, K, FRONT, outline((-.255, .390, .025), (.255, .390, .025), (.270, .212, .025), (-.270, .212, .025)), (0, 0, -.09), PLASTIC, HONEY, face=.2)
    side = S.front((1380, 322, .02), (1477, 328, .03), (1470, 362, .03), (1384, 365, .02)); hollow(c, K, FRONT, side, (0, 0, -.10), PLASTIC, HONEY, face=.12)
    K.area(FRONT, S.front((1416, 311, .01), (1470, 311, .01), (1470, 323, .01), (1416, 323, .01)), BLACK, face=.1, rim=0); K.area(FRONT, S.front((1420, 313.5, .004), (1467, 313.5, .004), (1467, 319.5, .004), (1420, 319.5, .004)), DRL, on=(BLACK,), face=.1)
    if lod < 2:
        for y in (.262, .306, .350): bar(c, K, FRONT, (.392, y), (.78, y), .009, PLASTIC, 8, -.016, flat=.6)
        for y in (.262, .306, .345): c.tube([(-.25, y, 2.075), (0, y, 2.085), (.25, y, 2.075)], .008, PLASTIC, n=6)
    split_ = lambda p: p[..., 1] - .168 - .02 * np.abs(p[..., 0]); K.cut(split_, K.mids()[:, 2] > 1.55); K.part[K.inside(split_) & (K.mids()[:, 2] > 1.62) & (K.part == PAINT)] = PLASTIC
    # rear end
    dif = outline((-.70, .10, 0), (.70, .10, 0), (.68, .30, .04), (.50, .335, .05), (0, .345, .3), (-.50, .335, .05), (-.68, .30, .04)); K.area(BACK, dif, PLASTIC, where=lambda q: q[:, 2] < -1.75, face=-.3); K.area(BACK, S.rear((1425, 790, .006), (1489, 791, .006), (1488, 800, .006), (1426, 800, .006)), REDLENS, where=lambda q: q[:, 2] < -1.2, face=.05)
    hollow(c, K, BACK, S.rear((1458, 806, .01), (1488, 805, .01), (1484, 830, .01), (1456, 832, .01)), (0, 0, .07), PLASTIC, UNDER, where=lambda q: q[:, 2] < -1.2, face=.05)
    c.lathe([(-.10, .050), (.012, .054), (.018, .058), (.016, .063), (0, .064), (-.10, .062)], 32, CHROME, at=(.431, .235, -2.035), axis=(0, 0, -1), mirror=True); c.disc((.431, .235, -1.99), (0, 0, -1), .052, UNDER, (0, 0, 0), 20, mirror=True)
    if lod < 2:
        for x in (.12, .26): c.box((x, .20, -1.96), (.005, .045, .09), PLASTIC, mirror=True)
        plate(c, .462, -2.110)
    # gaps, handles, sills
    if lod < 2:
        g = (.0045, .008)[lod]; K.groove(SIDE, door, g)
        K.groove(TOP, outline((.66, .72, .06), (.60, 1.35, .3), (.36, 1.93, .10), (0, 2.02, .5), (-.36, 1.93, .10), (-.60, 1.35, .3), (-.66, .72, .06), (0, .84, .6)), g, where=lambda q: (q[:, 1] > .5) & (q[:, 2] > .4))
        K.groove(BACK, outline((-.9, .60, 0), (.9, .60, 0), (.9, .2, 0), (-.9, .2, 0)), g, where=lambda q: (q[:, 2] < -1.75) & (q[:, 1] > .5))
        if hi: K.groove(SIDE, S.side((600, 236, .028), (650, 236, .028), (650, 253, .028), (600, 253, .028)), .004, .012); K.groove(TOP, oval((.80, -.98), .062, .066), .004, .005, where=lambda q: (q[:, 1] > .6) & (q[:, 0] > 0), face=.1)
        K.area(SIDE, S.side((126, 271, .006), (166, 270, .006), (164, 279, .006), (126, 280, .006)), LENS, rim=.003, rimpart=BLACK)
    sill = lambda p: p[..., 1] - .185; K.cut(sill, np.abs(K.mids()[:, 2]) < 1.0); K.part[K.inside(sill) & (np.abs(K.mids()[:, 2]) < .9) & (K.part == PAINT)] = PLASTIC; K.part[(K.norms()[:, 1] < -.6) & (K.mids()[:, 1] < .30) & np.isin(K.part, (PAINT, PLASTIC))] = UNDER
    wells(c, K, body)
    if lod < 2: shell(c, K, .93)
    cabin(c, C, T, K)
    door_mirror(c, (.905, .992, .315), (.100, .060, .105), (.755, .925, .35), C.eye)
    if lod < 2:
        for w in (1, -1): q, n = K.trace(FRONT, [(w * .02 if w > 0 else -.60, .935), (w * .30 if w > 0 else -.30, .925), (w * .58 if w > 0 else -.02, .955)], .014); c.tube(q, .007, WIPER, n=5)
        b, n = K.ray(FRONT, 0, .632); badge(c, b, n, (0, 1, 0), shield()); b, n = K.ray(BACK, 0, .535 + .02); badge(c, b, n, (0, 1, 0), shield(1.1))
    K.finish(c, (.0004, .0018, .010)[lod], (.22, .4, .8)[lod], (.075, .22, .5)[lod]); return c
NAME = 'kurogane'
def rim(lod, rear=False): return wheel(lod, R, .300, .245 if not rear else .295, 5, True, cap=shield(.75), split=.145, width=(.034, .021), disc=.185)
def brake(rear=False): return caliper(0, .185)
