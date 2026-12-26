# HAYATE ("swift wind"): a perfectly ordinary five-door family hatchback, and that is its disguise.
import types
from kit import *
from cabin import *
from rs import tiles, lamp, lining, tuck
WB = 1.303, 1.303; R = .300; TRACK = .742, .730; colour = (.012, .035, .16)
class Hull(Body): # as Body, but the section of the flanks and of the cabin is drawn over the height, and both screens are bowed
    def __call__(b, p):
        x, y, s = np.abs(p[..., 0]), p[..., 1], p[..., 2]; W = b.wide(s) - b.side(y) + b.flank(s, y); t = ss(b.x0, b.x1, x)
        T = b.bonnet(s + .10 * x * x * ss(1.0, 1.6, s)) * (1 - t) + b.wing(s) * t - b.crown * x * x + b.deck(x, s) - 2 * np.maximum(x - .60, 0) ** 2 * (ss(.6, 1.3, s) + ss(-1.1, -1.7, s)); d = smax(x - W, (y - T) * .92, b.kside); d = smax(d, np.maximum(b.bottom(s) - y, -9), b.kbot)
        d = smax(d, smax((s - b.nose(y) + b.sweepF(x) * (1 + b.upF * ss(.5, .9, y))) * .8, (b.tail(y) + b.sweepR(x) * (1 + b.upR * ss(.5, 1.0, y)) - s) * .8, .01), b.kend)
        z = s + b.bowF * x * x * ss(.0, .8, s) - b.bowR * x * x * ss(-.8, -1.5, s); c = smax((x - b.cab(s) + b.tumble(y)) * .9, (y - b.roof(z) + b.rcrown * x * x) * .82, b.kroof); c = smax(c, b.tail(y) + b.sweepR(x) + .07 - s, .04); c = np.maximum(c, np.maximum(s - b.cabf, .84 - y)); return smin(d, c, b.kcab)
def flank(s, y): # the raised edge round the arches, and the bumpers, which stand out a little below their split line
    f, r = np.hypot(s - WB[0], y - R), np.hypot(s + WB[1], y - R); return .020 * (1 - ss(.375, .475, f)) + .016 * (1 - ss(.365, .460, r)) + .005 * (ss(.476, .458, y) * ss(1.60, 1.68, s) + ss(.529, .511, y) * ss(-1.60, -1.68, s))
def deck(x, s): e = .37 + .24 * ss(1.95, .95, s); return .009 * gauss(x - e, .085) * ss(.85, 1.15, s) * ss(2.05, 1.85, s) + .006 * gauss(s + 1.925 - .10 * x * x, .028) * ss(.70, .60, x) # the two folds that run from the windscreen to the grille, and the lip on the tailgate
body = Hull(wbF=WB[0], wbR=WB[1], R=R, arch=.360, flank=flank, deck=deck, crown=.05, x0=.35, x1=.74, kside=.07, kbot=.03, kend=.05, upF=.12, upR=.2, bowF=.34, bowR=.34, rcrown=.07, kroof=.09, kcab=.085, cabf=1.16,
    bonnet=spl((-2.05, 1.064), (-1.9, 1.07), (-1.75, 1.043), (0.9, 0.982), (1.05, 0.973), (1.25, 0.9376), (1.45, 0.904), (1.65, 0.8611), (1.8, 0.8158), (1.92, 0.7591), (2.05, 0.6385)),
    wing=spl((-2.05, 1.021), (-1.85, 1.041), (-1.6, 1.034), (-1, 0.9853), (0, 0.9305), (0.8, 0.9043), (1.1, 0.92), (1.4, 0.8994), (1.65, 0.8345), (1.85, 0.7491), (2.05, 0.62)),
    wide=spl((-2.05, 0.7752), (-1.75, 0.7892), (-1.3, 0.8202), (-0.8, 0.8346), (0, 0.824), (0.8, 0.8124), (1.3, 0.8049), (1.65, 0.7861), (2.1, 0.7932)),
    side=spl((0.1, 0.03152), (0.25, 0.009208), (0.4, 0.000283), (0.55, -0.02029), (0.68, -0.01897), (0.78, -0.01051), (0.88, 0.004279), (0.96, 0.02676), (1.05, 0.0694)),
    bottom=spl((-2.02, .345), (-1.9, .318), (-1.75, .288), (-1.62, .262), (-1.45, .215), (-.9, .208), (0, .198), (.9, .192), (1.45, .175), (1.7, .163), (1.9, .172), (2.1, .20)),
    nose=spl((0.15, 1.999), (0.235, 2.001), (0.268, 2.04), (0.36, 2.06), (0.45, 2.098), (0.5, 2.086), (0.56, 2.069), (0.65, 2.01), (0.72, 2.009), (0.8, 1.976), (0.9, 1.921)),
    tail=spl((0.15, -1.95), (0.27, -1.986), (0.36, -1.981), (0.45, -2.005), (0.52, -2.013), (0.6, -1.981), (0.7, -1.957), (0.85, -1.973), (0.97, -1.95), (1.03, -1.939), (1.1, -1.915)),
    sweepF=spl((0, 0), (0.2, 0.02696), (0.35, 0.05771), (0.5, 0.07085), (0.62, 0.09509), (0.72, 0.1646), (0.79, 0.257), (0.86, 0.4102)),
    sweepR=spl((0, 0), (0.2, 0.002844), (0.35, 0.01918), (0.5, 0.06479), (0.62, 0.1049), (0.72, 0.1477), (0.79, 0.1982), (0.86, 0.3046)),
    roof=spl((-2.1, 0.8772), (-1.95, 0.9854), (-1.8, 1.074), (-1.65, 1.154), (-1.45, 1.251), (-1.25, 1.332), (-1.05, 1.378), (-0.75, 1.419), (-0.4, 1.4255), (-0.1, 1.4255), (0.1, 1.4055), (0.25, 1.3735), (0.4, 1.318), (0.6, 1.2135), (0.8, 1.109), (1, 1.008), (1.2, 0.9591), (1.45, 0.8727)),
    cab=spl((-1.95, 0.5477), (-1.6, 0.6614), (-1.2, 0.7458), (-0.6, 0.7343), (0, 0.7644), (0.5, 0.7718), (0.9, 0.7775), (1.2, 0.7721)),
    tumble=spl((0.8, 0.09219), (0.9, 0.02031), (1, 0.03221), (1.1, 0.05901), (1.2, 0.1023), (1.3, 0.1506), (1.42, 0.2017)))
box_ = (0, .10, -2.06), (.95, 1.48, 2.14)
C = Cabin(.345, -.13, .455, -.28, 1.105, .97, .585, .905, .665, .925, -1.24, .395, .765, floor=.235, mirror=(0, .115, .36), shelf=(.955, -1.66))
GREYC = (.085, .087, .094); T = style(hide=(.040, .041, .045), insert=CLOTH, insertcol=GREYC, trim=SOFT, trimcol=(.060, .061, .066), stitch=(.10, .10, .11), accent=(.05, .05, .055), dials='big', vents='slats', seat='lounge', gear='stick', rear=True, toggles=False, screen=(0, 0), carpet=(.026, .027, .030), metal=(.13, .13, .14)) # nothing in here is there to please
def swift(k=1): # three lines of wind on a wide plate
    slab = lambda x, y, w, h, r: outline((x + w, y + h, r), (x + w, y - h, r), (x - w, y - h, r), (x - w, y + h, r)) * k
    return [(slab(0, 0, .042, .024, .010), CHROME, (1, 1, 1)), (slab(0, 0, .038, .020, .008), ENAMEL, (.010, .014, .024))] + [(slab(x, y, w, .0024, .0020), CHROME, (1, 1, 1)) for x, y, w in ((.006, .010, .022), (-.007, 0, .024), (.009, -.010, .014))]
LETTERS = {'H': ((0, 0, 0, 1), (1, 0, 1, 1), (0, .5, 1, .5)), 'A': ((0, 0, .5, 1), (1, 0, .5, 1), (.22, .36, .78, .36)), 'Y': ((0, 1, .5, .48), (1, 1, .5, .48), (.5, .48, .5, 0)), 'T': ((0, 1, 1, 1), (.5, 1, .5, 0)), 'E': ((0, 0, 0, 1), (0, 1, 1, 1), (0, .5, .85, .5), (0, 0, 1, 0))}
def word(c, K, text, x, y, h, w, gap): # raised letters on the tailgate, read from behind
    for i, ch in enumerate(text):
        for a in LETTERS[ch]: q, n = K.trace(BACK, [(x + i * (w + gap) + a[0] * w, y + a[1] * h), (x + i * (w + gap) + a[2] * w, y + a[3] * h)], .001); c.tube(q, .0021, CHROME, n=4, up=n, flat=.8)
def strip(c, K, view, lo, hi, h, part, n=12): # flat moulding with bevelled edges between two lines of a view
    t = np.linspace(0, 1, n)[:, None]; a, na = K.trace(view, A(*lo[0]) * (1 - t) + A(*lo[1]) * t); b, nb = K.trace(view, A(*hi[0]) * (1 - t) + A(*hi[1]) * t); u = unit(b - a); c.loft(np.stack([a - na * .004, a + na * h * .6, a + na * h + u * .004, b + nb * h - u * .004, b + nb * h * .6, b - nb * .004], 1), part, mirror=True)
def pan(c, K, x=.74, inner=.50, ends=(1.76, -1.66)): # as floor() in rs.py, for a shorter car: a few large faces take the place of the fine mesh below
    m = K.mids(); w = (K.part == UNDER) & (K.norms()[:, 1] < -.93) & (np.abs(m[:, 0]) < x - .02) & (m[:, 1] < body.bottom(m[:, 2]) + .02) & (m[:, 2] < ends[0] - .04) & (m[:, 2] > ends[1] + .04); K.drop(w); a = body.arch; e = [ends[0], WB[0] + a, WB[0] - a, a - WB[1], -a - WB[1], ends[1]]
    for i in range(5): s_ = np.linspace(e[i], e[i + 1], 2 if i in (0, 4) else 4); c.loft([[(k * (inner if i % 2 else x - .01), body.bottom(s) + .004, s) for k in (-1, 0, 1)] for s in s_], UNDER, closed=False)
def clear(c, k0, lod): # the rear bench and the side trim reach back between the wheels: what stands in the wheel arches moves inwards, or above them
    b = sum(len(p) for p in c.P[:k0])
    for k in range(k0, len(c.P)):
        P = c.P[k]
        w = (np.abs(P[:, 0]) > .505) & (np.hypot(P[:, 2] + WB[1], P[:, 1] - R) < .38)
        if len(P) < 500 and np.ptp(P[:, 1]) > .3: P[w, 1] = .70
        else: P[w, 0] = np.sign(P[w, 0]) * .505
        if len(c.T[k]) > 1000 and not lod: m = types.SimpleNamespace(P=P, N=c.N[k], T=c.T[k] - b, part=c.M[k], col=c.C[k], dip=np.zeros(len(P))); [Skin.thin(m, .0009, .25, .25) for _ in range(3)]; c.T[k], c.M[k], c.C[k] = m.T + b, m.part, m.col # cloth, seen through glass
        b += len(P)
def make(lod):
    c = Car(lod); K = Skin(body, (-.95, *box_[0][1:]), box_[1], (.050, .070, .100)[lod], fine=(.028, .06, .09)[lod]); hi = lod == 0; K.adapt((.0007, .003, .008)[lod], (.019, .04, .075)[lod], (.16, .30, .50)[lod], lambda p: (p[:, 1] > .2) & (np.minimum(np.hypot(p[:, 2] - WB[0], p[:, 1] - R), np.hypot(p[:, 2] + WB[1], p[:, 1] - R)) > .33))
    ring = lambda p: np.minimum(np.hypot(p[..., 2] - WB[0], p[..., 1] - R) - .431, np.hypot(p[..., 2] + WB[1], p[..., 1] - R) - .416)
    if hi: K.near(ring, .024, .012)
    fw, bk = (lambda q: q[:, 2] > 1.5), (lambda q: q[:, 2] < -1.55); g = (.0045, .008, .01)[lod]
    # side windows, one in each door, with the thick painted pillar between them; black mouldings along their foot
    front = pane(c, K, SIDE, outline((.752, .886, .006), (.563, 1.080, .30), (.407, 1.179, .4), (.254, 1.253, .4), (.056, 1.304, .3), (-.244, 1.327, .022), (-.163, .948, .008), (.467, .917, 0)), rim=.008, frame=.005, face=.1)
    rear = pane(c, K, SIDE, outline((-.371, 1.327, .02), (-.611, 1.321, .5), (-.900, 1.294, .4), (-1.049, 1.236, .10), (-1.103, 1.165, .15), (-1.114, 1.095, .1), (-1.108, 1.005, .008), (-.313, .955, .008)), rim=.008, frame=.005, face=.1)
    K.area(SIDE, outline((.80, .80, 0), (.572, .80, 0), (.572, 1.20, 0), (.80, 1.20, 0)), PLASTIC, on=(front, BLACK), where=lambda q: (q[:, 1] < 1.09) & (q[:, 2] > .5)); K.area(SIDE, outline((-.970, 1.35, 0), (-.996, 1.35, 0), (-.951, .95, 0), (-.921, .95, 0)), BLACK, on=(rear,))
    foot = spl((-1.112, .9865), (-.643, .9595), (-.227, .9310), (.272, .9055), (.772, .8770)); K.area(SIDE, lambda p: np.maximum(np.abs(p[..., 1] - foot(p[..., 2]) - .0080) - .0085, np.abs(p[..., 2] + .170) - .944), PLASTIC, on=(PAINT, BLACK, SEAL), fine=(.012, .02, .06)[lod], where=lambda q: (q[:, 1] > .84) & (q[:, 1] < 1.05))
    # windscreen with the dark trough at its foot; rear window with a broad black border
    up = lambda q: (q[:, 2] > .1) & (q[:, 2] < 1.2) & (q[:, 1] > .9); pane(c, K, FRONT, outline((-.1, 1.353, 0), (.300, 1.349, .5), (.522, 1.336, .025), (.584, 1.206, .3), (.632, 1.072, .3), (.652, .985, .018), (.300, 1.004, .5), (-.1, 1.008, 0)), rim=.022, frame=.006, where=up, face=.1)
    edge = lambda x: 1.168 - .62 * x * x; K.area(TOP, lambda p: np.maximum(np.maximum((p[..., 2] - edge(np.abs(p[..., 0]))) * .8, np.abs(p[..., 0]) - .672), .80 - p[..., 2]), PLASTIC, where=lambda q: (q[:, 2] > .78) & (q[:, 1] < 1.03) & (q[:, 1] > .90), sink=.004, face=.2)
    gv = View(0, .72, -.69); pt = lambda v, x, w, r: (*(gv.flat(K.ray(v, abs(x), w)[0]) * (1 if x > 0 else -1, 1)), r) # the foot of the glass lies almost flat before the lip: from above it is well defined
    pane(c, K, gv, outline(pt(BACK, -.1, 1.357, 0), pt(BACK, .300, 1.350, .5), pt(BACK, .522, 1.328, .02), pt(BACK, .560, 1.190, .5), pt(TOP, .598, -1.690, .02), pt(TOP, .300, -1.712, .5), pt(TOP, -.1, -1.718, 0)), rim=(.045 if lod < 2 else .03), frame=.006, where=lambda q: (q[:, 2] < -1.05) & (q[:, 1] > .98), face=.05)
    # face: clear lamps with two reflectors, slim grille with flat slats, bumper with a split line, an opening with fog lamps
    hd = View(.42, .10, .9); hl = lamp(K, hd, (FRONT, .413, .611, .008), (FRONT, .450, .662, .02), (FRONT, .504, .713, .05), (FRONT, .570, .733, .06), (FRONT, .653, .746, .05), (SIDE, 1.755, .752, .04), (SIDE, 1.697, .740, .040), (SIDE, 1.683, .706, .05), (SIDE, 1.700, .640, .03), (SIDE, 1.730, .620, .03), (FRONT, .745, .607, .04), (FRONT, .600, .607, .3))
    if lod == 2: K.area(hd, hl, BOWL, rim=.012, rimpart=BLACK, face=.05); K.area(FRONT, oval((.555, .665), .045, .035, n=10), DRL, on=(BOWL,), face=.05, where=fw)
    else: hollow(c, K, hd, hl, -hd.d * .062, BRUSHED, BRUSHED, LENS, rim=.0045, rimpart=BLACK, face=.05)
    if lod < 2:
        ax = unit(A(.10, 0, 1))
        for x, y, r, b in ((.496, .652, .036, .010), (.592, .667, .050, .013)): o = K.ray(FRONT, x, y)[0] - ax * .050; c.lathe([(0, .004), (.004, r * .45), (.012, r * .75), (.028, r), (.031, r + .002), (.027, r + .004)], 30, BOWL, at=o, axis=ax, mirror=True); c.lathe([(.002, b), (.018, b), (.024, b * .6), (.025, .0001)], 16, BULB, at=o, axis=ax, mirror=True); c.lathe([(.024, b * .95), (.029, b * .6), (.029, .0001)], 16, CHROME, at=o, axis=ax, mirror=True)
        o, n = K.ray(FRONT, .690, .672); d = unit(A(.45, 0, 1)); c.lathe([(0, .010), (.012, .024), (.022, .032), (.024, .034)], 24, BOWL, at=o - n * .046, axis=d, mirror=True); c.disc(o - n * .036, d, .013, BLINK, seg=14, dome=.008, mirror=True); o, n = K.ray(FRONT, .545, .628); c.disc(o - n * .030, ax, .008, DRL, seg=12, dome=.004, mirror=True) # indicator and side light
    gr = outline((-.1, .712, 0), (.322, .710, .016), (.343, .697, .010), (.306, .626, .016), (.283, .612, .012), (-.1, .612, 0)); hollow(c, K, FRONT, gr, (0, 0, -.045), PLASTIC, HONEY, where=fw, rim=.003, rimpart=BLACK, face=.05)
    if lod < 2:
        for y in (.6285, .6455, .6625, .6795, .6965): x = .287 + (y - .612) * .56; q, n = K.trace(FRONT, [(x * t, y) for t in np.linspace(-1, 1, 11 if hi else 7)], -.004); q = q - (0, 0, .002); c.loft([[p + (0, -.0045, -.012), p + (0, -.0045, 0), p + (0, .0010, .0025), p + (0, .0045, -.012)] for p in q], PLASTIC)
    s1, s2 = .467, .520
    if lod < 2: K.groove(FRONT, outline((-.1, .524, 0), (.291, .524, .005), (.291, .400, 0), (-.1, .400, 0)), g * .7, where=lambda q: (q[:, 2] > 1.9) & (np.abs(q[:, 1] - .47) < .062) & (np.abs(q[:, 0]) > .17) & (np.abs(q[:, 0]) < .32), face=.1) # the panel for the plate
    it = outline((-.1, .399, 0), (.300, .396, .5), (.600, .386, .02), (.650, .345, .03), (.650, .296, .02), (.612, .279, .02), (.300, .277, .5), (-.1, .277, 0)); hollow(c, K, FRONT, it, (0, 0, -.085), PLASTIC, UNDER, where=fw, face=.05)
    if lod < 2:
        q, n = K.trace(FRONT, [(.462 * t, .339) for t in np.linspace(-1, 1, 13)], -.006); c.tube(q, .0075, PAINT, n=6, up=(0, 1, 0), flat=.55); q, n = K.trace(FRONT, [(.60 * t, .305) for t in np.linspace(-1, 1, 13)], -.030); c.tube(q, .006, PLASTIC, n=6, up=(0, 1, 0), flat=.6)
        o, n = K.ray(FRONT, .515, .347); d = unit(n * .35 + (0, 0, 1)); u = unit(np.cross(A(0, 1, 0), d)); v = np.cross(d, u); o = o - n * .012; c.box(o - d * .034, (.060, .034, .030), PLASTIC, axes=[u, v, d], mirror=True); tiles(c, [o - d * .002], [d], (.049, .0235), BOWL); c.disc(o - d * .001, d, .012, BULB if hi else BOWL, seg=14, dome=.006, mirror=True)
        if hi: tiles(c, [o + d * .008], [d], (.051, .0255), LENS); c.box(o + d * .003 + u * .0525, (.0025, .028, .006), PLASTIC, axes=[u, v, d], mirror=True); c.box(o + d * .003 - u * .0525, (.0025, .028, .006), PLASTIC, axes=[u, v, d], mirror=True)
        plate(c, .474, K.ray(FRONT, 0, .455)[0][2] + .010, False)
    # tall tail lamps at the corners: red, amber, clear, red
    tv = View(.6, 0, -.8); tl = lamp(K, tv, (BACK, .603, .963, .006), (BACK, .677, .949, .06), (SIDE, -1.773, .920, .05), (SIDE, -1.744, .811, .2), (SIDE, -1.711, .674, .006), (BACK, .700, .661, .2), (BACK, .537, .661, .005)); K.area(tv, tl, REDLENS, rim=.0045, rimpart=BLACK, where=bk, face=.02); on = (REDLENS,)
    for y0, y1, part in ((.8085, .857, BLINK), (.752, .8055, REVERSE)) + (((.866, .915, BRAKE), (.695, .744, TAIL)) if lod < 2 else ((.68, .744, TAIL),)): K.area(tv, lambda p, y0=y0, y1=y1: np.maximum(np.abs(p[..., 1] - (y0 + y1) / 2) - (y1 - y0) / 2, sd(tl, tv.flat(p)) + (.005 if lod < 2 else .02)), part, on=on, where=bk, face=.02, fine=(.014, .03, .07)[lod])
    # tailgate: raised bar with the lock, recess for the plate
    if lod < 2:
        hollow(c, K, BACK, outline((-.298, .846, .012), (.298, .846, .012), (.298, .664, .030), (-.298, .664, .030)), (0, 0, .013), PAINT, PAINT, where=bk, face=.05); q, n = K.trace(BACK, [(x, .874) for x in np.linspace(-.316, .316, 13)], 0); c.loft([[p - m * .003 + (0, -.0255, 0), p + m * .010 + (0, -.0245, 0), p + m * .013 + (0, -.017, 0), p + m * .011 + (0, .014, 0), p + m * .004 + (0, .0235, 0), p - m * .003 + (0, .0245, 0)] for p, m in zip(q, n)], PAINT)
        plate(c, .755, K.ray(BACK, 0, .755)[0][2] + .003); p, n = K.ray(BACK, 0, .866); c.lathe([(.008, .0125), (.0155, .0125), (.0165, .010)], 18, PLASTIC, at=p, axis=n); c.disc(p + n * .0162, n, .0095, CHROME, seg=14); c.box((0, .588, K.ray(BACK, 0, .588)[0][2] + .002), (.052, .0125, .010), PAINT, r=.005)
        b, n = K.ray(BACK, 0, .955); badge(c, b, n, (0, 1, 0), swift(.95)); b, n = K.ray(FRONT, 0, .662); badge(c, b + (0, 0, .004), A(0, .12, 1), (0, 1, 0), swift(1.25))
        if hi: word(c, K, 'HAYATE', .414, .888, .0195, .0165, .0065)
    # gaps: doors, bonnet, tailgate, arches and bumpers
    if lod < 2:
        thin = g * .7; dv = View(1, .42, .16); K.groove(dv, lamp(K, dv, *((SIDE, *q) for q in ((.775, .981, .05), (.825, .876, .15), (.860, .756, .2), (.873, .640, .3), (.866, .490, .3), (.836, .300, .004), (-.866, .304, .004), (-.886, .418, .2), (-.925, .515, .2), (-.997, .612, .2), (-1.071, .676, .15), (-1.130, .725, .08), (-1.165, .821, .2), (-1.180, .930, .3), (-1.180, 1.070, .3), (-1.158, 1.182, .15), (-1.084, 1.262, .12), (-.944, 1.323, .3), (-.612, 1.359, .5), (-.055, 1.353, .5), (.168, 1.317, .4), (.409, 1.228, .5), (.608, 1.118, .4)))), g, face=.1)
        jB = spl((.30, -.216), (.547, -.2055), (.805, -.2075), (.932, -.227), (1.138, -.268), (1.36, -.315)); K.groove(SIDE, lambda p: (p[..., 2] - jB(p[..., 1])) * .98, g, face=.1, on=(PAINT, PLASTIC), where=lambda q: (q[:, 1] > .302) & (q[:, 1] < 1.358) & (np.abs(q[:, 2] + .26) < .10))
        K.groove(SIDE, ring, thin, .004, where=lambda q: (np.abs(ring(q)) < .05) & (q[:, 1] > .302) & np.where(q[:, 2] > 0, (q[:, 1] > s1) | (q[:, 2] < WB[0]), (q[:, 1] > s2) & (q[:, 2] < -1.04)))
        K.groove(SIDE, lambda p: p[..., 1] - .627 - .25 * np.minimum(p[..., 2] - 1.569, 0), thin, .005, where=lambda q: (q[:, 2] > 1.44) & (q[:, 2] < 1.704) & (np.abs(q[:, 1] - .62) < .06)); K.groove(SIDE, lambda p: p[..., 1] - .667 - .35 * np.minimum(-p[..., 2] - 1.531, 0), thin, .005, where=lambda q: (q[:, 2] < -1.40) & (q[:, 2] > -1.713) & (np.abs(q[:, 1] - .65) < .06))
        K.groove(FRONT, lambda p: p[..., 1] - s1, thin, .005, where=lambda q: (q[:, 2] > 1.56) & (np.abs(q[:, 1] - s1) < .05), face=-.3); K.groove(BACK, lambda p: p[..., 1] - s2, thin, .005, where=lambda q: (q[:, 2] < -1.56) & (np.abs(q[:, 1] - s2) < .05), face=-.3)
        side = spl((.84, .672), (.97, .712), (1.25, .708), (1.51, .680), (1.81, .652)); K.groove(TOP, lambda p: np.abs(p[..., 0]) - side(p[..., 2]), g, where=lambda q: (q[:, 1] > .735) & (q[:, 2] > .885) & (q[:, 2] < 1.84) & (np.abs(q[:, 0]) > .55), face=.1)
        low = spl((0, .578), (.20, .578), (.328, .580), (.374, .590), (.412, .616)); K.groove(FRONT, lambda p: (p[..., 1] - low(np.abs(p[..., 0]))) * .9, g * 1.3, where=lambda q: (np.abs(q[:, 0]) < .418) & (q[:, 2] > 1.9) & (np.abs(q[:, 1] - .59) < .06), face=.05)
        K.groove(BACK, outline((-.1, 1.30, 0), (.70, 1.30, 0), (.636, 1.040, .02), (.613, 1.000, .03), (.599, .962, .08), (.533, .661, .06), (.520, .612, .022), (-.1, .612, 0)), g, where=lambda q: (q[:, 2] < -1.62) & (q[:, 1] < 1.035), face=.02)
        if hi: gut = spl((-1.14, .524), (-.75, .512), (-.35, .507), (0, .510), (.30, .524)); K.groove(TOP, lambda p: np.abs(p[..., 0]) - gut(p[..., 2]), thin, .005, where=lambda q: (q[:, 1] > 1.30) & (q[:, 2] > -1.14) & (q[:, 2] < .30) & (np.abs(q[:, 0]) > .4), face=.1)
        if hi: K.groove(SIDE, oval((-1.557, .830), .077, .077, n=48), .0035, .005, where=lambda q: q[:, 0] > 0); K.area(SIDE, oval((-1.628, .826), .014, .006, n=16), BLACK, where=lambda q: q[:, 0] > 0, sink=.004, fine=.008)
    # door handles in their dark cups, rubbing strips, repeaters on the wings
        for x, y in ((-.0685, .7795), (-.9475, .820)):
            m = A(x, y); cup = outline((x + .091, y - .044, .020), (x + .089, y + .040, .026), (x - .089, y + .045, .020), (x - .091, y - .038, .026)); K.area(SIDE, cup, PLASTIC, fine=(.012, .02)[lod]); hi and hollow(c, K, SIDE, outline((x + .066, y - .024, .010), (x + .066, y + .022, .010), (x - .048, y + .024, .010), (x - .048, y - .022, .010)), (-.016, 0, 0), PLASTIC, UNDER, on=(PLASTIC,)); strip(c, K, SIDE, (m + (.062, -.004), m + (-.044, -.002)), (m + (.062, .024), m + (-.044, .026)), .007, PLASTIC, 5)
    K.area(SIDE, outline((1.146, .7205, .012), (1.143, .7515, .012), (1.074, .746, .014), (1.074, .7205, .014)), BLINK, rim=.003, rimpart=BLACK, fine=(.010, .02, .06)[lod], sink=-.003)
    if lod < 2:
        strip(c, K, SIDE, ((.847, .481), (-.200, .505)), ((.850, .522), (-.200, .546)), .009, PLASTIC); strip(c, K, SIDE, ((-.213, .505), (-.893, .525)), ((-.213, .546), (-.924, .566)), .009, PLASTIC)
    else: strip(c, K, SIDE, ((.847, .481), (-.893, .525)), ((.850, .522), (-.924, .566)), .014, PLASTIC, 3); c.box((0, .88, -1.45), (.60, .10, .28), UNDER) # and a boot, so that nobody looks at the tail lamps from inside
    # dark sills and lip under the bumper
    sill = lambda p: p[..., 1] - np.where(p[..., 2] > 1.4, .262, np.where(p[..., 2] < -1.4, .1, .300 - .012 * p[..., 2])); edge = lambda p: p[..., 1] - body.bottom(p[..., 2]) - .013
    for F, part, over in ((sill, PLASTIC, (PAINT,)), (edge, UNDER, (PAINT, PLASTIC)))[:2 if hi else 1]: K.near(F, (.05, .06, .12)[lod]); K.cut(F, K.mids()[:, 1] < .42); K.part[K.inside(F) & np.isin(K.part, over)] = part
    if not hi: low = (K.mids()[:, 1] < .36) & np.isin(K.part, (PAINT, PLASTIC)); K.part[low & (K.norms()[:, 1] < -.80)] = PLASTIC; K.part[low & (K.norms()[:, 1] < -.93)] = UNDER
    wells(c, K, body); pan(c, K)
    if lod < 2: lining(c, K, .955, (.34, .34, .33))
    k0 = len(c.P); cabin(c, C, T, K); tuck(c, body, k0); clear(c, k0, lod)
    door_mirror(c, (.890, .991, .575), (.093, .055, .080), (.775, .925, .650), C.eye, sharp=.60)
    if lod < 2:
        for pts in (((.02, .990), (.30, .990), (.575, .985)), ((-.55, .985), (-.30, .992), (-.02, .994))): q, n = K.trace(FRONT, pts, .020); c.tube(q, [.008, .007, .005], WIPER, n=5); c.tube([q[0] - (0, .02, 0), q[0]], .013, PLASTIC, n=7)
        q, n = K.trace(TOP, [(0, -1.738), (-.10, -1.731), (-.32, -1.716), (-.55, -1.684)], .022); c.tube(q, [.015, .012, .008, .005], WIPER, n=6, flat=.8); o, n = K.ray(TOP, 0, -1.738); c.lathe([(-.01, .020), (.022, .018), (.032, .012), (.033, .0001)], 14, PLASTIC, at=o, axis=n)
        o, n = K.ray(BACK, 0, 1.298); c.box(o - n * .022, (.142, .013, .010), BRAKE, axes=[(1, 0, 0), np.cross(n, A(1, 0, 0)), n]) # high brake light behind the glass
        o, n = K.ray(TOP, 0, -1.070); c.lathe([(-.004, .021), (.006, .019), (.016, .010), (.034, .0055)], 14, PLASTIC, at=o, axis=(0, 1, -.35)); e = A(0, 1.727, -1.310); c.tube([o + (0, .025, -.010), o * .82 + e * .18, e], [.0048, .0030, .0022], PLASTIC, n=6)
    c.lathe([(0, .0235), (.16, .0235), (.162, .0215), (.10, .0200)], 18, BRUSHED, (.38, .37, .36), (-.390, .303, -1.800), (0, -.05, -1)); c.disc((-.390, .299, -1.88), (0, 0, -1), .021, UNDER, seg=12)
    if lod < 2: c.solid(lambda p: box(p, A(-.36, .300, -1.70), A(.16, .055, .13), .05), (-.56, .22, -1.86), (-.16, .38, -1.54), .035, UNDER, (.5, .5, .5)) # the silencer hangs behind the bumper
    lim = (.0007, .0036, .0065)[lod], (.14, .45, .60)[lod], (.064, .45, .40)[lod]; [K.thin(*lim) for _ in range(3)]; K.finish(c, *lim); return c
NAME = 'hayate'
def rim(lod, rear=False): # steel wheel behind a silver cover with nine broad blades
    w = .185; r = .203; c = wheel(lod, R, r, w, 0, False, cap=None, disc=.128, dish=.012, col=(.60, .61, .63), bolts=0); X = w / 2; col = (.66, .67, .69); n = (90, 54, 27)[lod]
    face = spl((0, .000), (.045, .000), (.075, .001), (.105, -.002), (.150, -.004), (.190, -.009), (.206, -.014)); prof = lambda a, b, k: [(X + float(face(q)), q) for q in np.linspace(a, b, k)]
    c.lathe([(X - .012, .024)] + prof(.026, .104, 6), n, RIMC, col); c.lathe(prof(.188, .204, 3) + [(X - .020, .2065), (X - .030, .206)], n, RIMC, col); c.lathe([(X - .034, .190), (X - .036, .05)], 30, UNDER, (.6, .6, .6))
    m = (7, 4, 3)[lod]; rs = np.linspace(.1035, .189, (9, 5, 3)[lod])
    for i in range(9): # between two blades lies a slot that opens quickly and then runs parallel to the edge
        a0 = math.pi / 2 - .14 + i * 2 * math.pi / 9; G = []
        for q in rs: gap = .086 * ss(.098, .150, q) ** .75; h = (q * 2 * math.pi / 9 - gap) / 2 / q; u = np.linspace(-1, 1, m); e = X + float(face(q)) + .0045 * (1 - u * u) * ss(.10, .13, q) * ss(.200, .180, q); a = a0 + u * h; G.append(np.vstack([[(X - .026, q * math.cos(a[0]), q * math.sin(a[0]))], np.stack([e, q * np.cos(a), q * np.sin(a)], 1), [(X - .026, q * math.cos(a[-1]), q * math.sin(a[-1]))]]))
        G = np.array(G)
        for sl in (slice(0, 2), slice(1, -1), slice(-2, None)): # face and both flanks apart, for a crisp edge
            Q = G[:, sl]; N = unit(np.cross(np.gradient(Q, axis=0), np.gradient(Q, axis=1))); want = A(1, 0, 0) if Q.shape[1] > 2 else None; ref = N @ want if want is not None else (N * (Q - G[:, 1:-1].mean(1, keepdims=True))).sum(-1); N = np.where((ref.mean() < 0), -N, N); k = Q.shape[1]; t = [f for a in range(len(rs) - 1) for b in range(k - 1) for f in ((a * k + b, a * k + b + 1, a * k + k + b + 1), (a * k + b, a * k + k + b + 1, a * k + k + b))]; t = np.array(t); P = Q.reshape(-1, 3); N = N.reshape(-1, 3); f = (np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]) * N[t].sum(1)).sum(1) < 0; t[f] = t[f][:, ::-1]; c.add(P, N, t, RIMC, col)
    c.lathe([(X - .004, .0275), (X + .0015, .0270), (X + .002, .0245), (X - .001, .0235)], 24, RIMC, (.30, .30, .32)); c.disc((X - .001, 0, 0), (1, 0, 0), .024, ENAMEL if not lod else RIMC, (.10, .105, .115), 24, dome=.002)
    if lod == 0: badge(c, (X + .001, 0, 0), (1, 0, 0), (0, 1, 0), swift(.44), .002)
    return c
def brake(rear=False): return caliper(0, .128, (.16, .16, .165))
