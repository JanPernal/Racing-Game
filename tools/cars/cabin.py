# Inside of the cars. One description for all: a car gives the places (C, the same numbers the game reads as struct Cabin) and a style (T).
from kit import *
class Cabin: # x of the driver (right-hand drive), hip and head points, dashboard, half width between the doors, belt line, rear wall, hub of the steering wheel; floor
    def __init__(s, x, hipS, hipY, headS, headY, dashF, dashR, dashY, width, belt, back, wheelS, wheelY, floor=.20, mirror=(0, .085, .40), shelf=None): s.__dict__.update({k: v for k, v in locals().items() if k != 's'}); s.eye = A(x, headY + .035, headS + .10)
    def row(s): return ' '.join(f'{v:.3f}' for v in (s.x, s.hipS, s.hipY, s.headS, s.headY, s.dashF, s.dashR, s.dashY, s.width, s.belt, s.back, s.wheelS, s.wheelY))
BLACKL = (.045, .045, .048); GREY = (.10, .10, .105)
def style(**k): d = dict(hide=BLACKL, accent=(.30, .30, .31), insert=SUEDE, insertcol=(.06, .06, .064), trim=CARBON, trimcol=(1, 1, 1), stitch=(.45, .42, .36), dials='twin', dialcol=(.95, .96, 1), screen=(.115, .062), screenpos='dash', vents='round', seat='sport', gear='stick', rear=False, carpet=(.022, .022, .024), metal=(.55, .55, .56), toggles=True, console=0, ambient=None); d.update(k); return type('T', (), d)
def seat(car, C, T, x, back=False): # a seat with side bolsters, inset middle panels and seams
    w0 = .215; tall = {'sport': .43, 'lounge': .40, 'bucket': .42}[T.seat]; bol = {'sport': .075, 'lounge': .052, 'bucket': .10}[T.seat]; o = A(x, C.hipY, C.hipS)
    def f(p):
        q = p - o; q = np.stack([np.abs(q[..., 0]), q[..., 1], q[..., 2]], -1); c = turn(q, (0, -.10, .10), .14); b = turn(q, (0, .22, -.20), .24); d = box(c, 0, A(w0 - .01, .062, .26), .05); d = smin(d, box(c, A(w0, .045, .01), A(.040, .060, .235), .036), .035)
        wb = .225 - .045 * ss(.05, .38, b[..., 1]); y = b[..., 1]; d = smin(d, box(b, A(0, .02, -.035), A(.20, .33, .045), .045), .05); s_ = np.stack([q[..., 0] - wb, y + .05, b[..., 2] - .005 - bol * .25], -1); d = smin(d, box(s_, 0, A(.036, .26, .040 + bol * .55), .034), .085)
        if T.seat == 'lounge': d = smin(d, box(b, A(0, tall + .06, -.02), A(.135, .075, .040), .036), .008)
        else: d = smin(d, box(b, A(0, tall, -.032), A(.105, .11, .040), .038), .13)
        return smax(d, -capsule(b, A(.075, .30, -.2), A(.075, .30, .2), .022, .022) if T.seat == 'bucket' else d - 1, .006)
    K = Skin(f, o + A(-.31, -.24, -.55), o + A(.31, .80, .48), (.030, .055, .09)[car.lod], LEATHER, fine=(.020, .05, .09)[car.lod]); K.col[:] = T.hide
    if car.lod == 0:
        K.adapt(.0012, .014, .30); on = (LEATHER,); L = lambda p: p - A(x, 0, 0); ix = lambda p: np.stack([np.abs(p[..., 0] - x), p[..., 1] - C.hipY], -1); front = lambda p: (p[:, 1] > C.hipY + .02) & (p[:, 2] < C.hipS + .12)
        up = outline((-.2, .10, 0), (.135, .10, .03), (.150, .30, .06), (.125, .53, .04), (-.2, .53, 0)); F = lambda p: sd(up, ix(p)); V = type('V', (), dict(faces=lambda s, n, p: n[:, 2], flat=lambda s, p: ix(p), d=A(0, 0, 1)))(); K.area(V, up, T.insert, T.insertcol, on, rim=.004, rimpart=SEAL, rimcol=(.02,) * 3, where=front, face=.1); 
        lo = outline((-.2, .06, 0), (.140, .06, .04), (.150, .33, .05), (-.2, .33, 0)); iz = lambda p: np.stack([np.abs(p[..., 0] - x), p[..., 2] - C.hipS], -1); W = type('W', (), dict(faces=lambda s, n, p: n[:, 1], flat=lambda s, p: iz(p), d=A(0, 1, 0)))(); K.area(W, lo, T.insert, T.insertcol, on, rim=.004, rimpart=SEAL, rimcol=(.02,) * 3, where=lambda p: (p[:, 1] < C.hipY + .12) & (p[:, 1] > C.hipY - .10), face=.4)
        for y in (.18, .26, .34, .42): # quilting across the back
            g = lambda p, y=y: p[..., 1] - C.hipY - y; K.cut(g, (K.part == T.insert) & (np.abs(g(K.mids())) < .04)); v = np.where(np.abs(g(K.P)) < 3e-4)[0]; v = np.intersect1d(v, K.T[K.part == T.insert].ravel()); K.dip[v] = .005
    K.finish(car, (.0010, .004, .01)[car.lod], .2, (.25, .5, .9)[car.lod])
    if car.lod == 0:
        for sg in (1, -1): # rails, buckle, belt
            car.box((x + sg * .16, C.floor + .035, C.hipS + .06), (.018, .022, .26), BRUSHED, T.metal)
        car.box((x - math.copysign(.262, x), C.hipY + .02, C.hipS + .02), (.012, .050, .016), PLASTIC, axes=[(1, 0, 0), (0, 1, .25), (0, -.25, 1)]); car.box((x - math.copysign(.262, x), C.hipY + .072, C.hipS + .035), (.013, .010, .016), ENAMEL, (.5, .02, .02))
def cabin(car, C, T, body): # body: the skin of the body, which the doors must stay inside
    car.inside = True; furnish(car, C, T, body); car.inside = False
def furnish(car, C, T, body):
    lod = car.lod; fl = C.floor; mid = (C.dashF + C.dashR) / 2; half = (C.dashF - C.dashR) / 2
    if lod == 2: car.box((0, (fl + C.belt - .1) / 2, (C.dashF + C.back) / 2), (C.width, (C.belt - .1 - fl) / 2, (C.dashF - C.back) / 2), UNDER, (.03, .03, .03)); return
    car.box((0, fl, (C.dashF + C.back) / 2 + .1), (C.width + .04, .012, (C.dashF - C.back) / 2 + .1), CARPET, T.carpet); car.box((0, (fl + C.dashY) / 2, C.dashF + .02), (C.width + .04, (C.dashY - fl) / 2, .01), CARPET, T.carpet)
    for sg in (1, -1): seat(car, C, T, sg * C.x)
    by = C.belt - .02; car.box((0, (fl + by) / 2, C.back), (C.width, (by - fl) / 2, .03), CARPET, T.carpet)
    if T.rear: # bench
        f = lambda p: smin(smin(box(np.stack([np.abs(p[..., 0]) - .33, p[..., 1], p[..., 2]], -1), A(0, C.hipY - .05, C.back + .30), A(.30, .075, .25), .06), box(turn(np.stack([np.abs(p[..., 0]) - .33, p[..., 1], p[..., 2]], -1), (0, C.hipY + .24, C.back + .10), .22), 0, A(.29, .30, .06), .055), .05), box(turn(np.stack([np.abs(p[..., 0]) - .33, p[..., 1], p[..., 2]], -1), (0, C.hipY + .60, C.back + .02), .22), 0, A(.12, .075, .035), .035), .01)
        car.solid(f, (-.72, fl, C.back - .1), (.72, C.hipY + .75, C.back + .62), .036, LEATHER, T.hide)
    else: car.box((0, by - .015, C.back + .17), (C.width, .015, .19), CARPET, T.carpet)
    # dashboard: a padded top, a band of trim, a lower part, open vents
    vents = [(-C.width + .09), -.165, .165, C.width - .09]; yb = C.dashY - .105; W = C.width + .02; round_ = T.vents == 'round'
    def top(p): q = np.stack([p[..., 0], p[..., 1] + .10 * (np.abs(p[..., 0]) / W) ** 3 * .25, p[..., 2]], -1); d = box(q, A(0, C.dashY - .045, mid + .01), A(W, .040, half + .02), .034); h = p - A(C.x, C.dashY + .012, C.dashR + .100); return smax(smin(d, box(h, 0, A(.215, .034, .105), .032), .05), -box(p, A(C.x, C.dashY - .080, C.dashR), A(.203, .058, .060), .012), .008) if T.dials != 'screen' else d # with a recess for the dials
    def low(p): d = box(p, A(0, C.dashY - .245, mid + .05), A(W, .085, half - .03), .05); d = smin(d, box(p, A(0, C.dashY - .30, C.dashR + .06), A(.16, .13, .06), .03), .05); return smax(d, -box(p, A(0, C.dashY - .33, C.dashR), A(.12, .05, .06), .02), .01)
    if lod: car.box((0, C.dashY - .12, mid), (W, .12, half), SOFT, T.hide, r=.03)
    else:
        for f, a, b in ((top, .13, .07), (low, .46, -.12)): K = Skin(f, (-W - .03, C.dashY - a, C.dashR - .06), (W + .03, C.dashY + b, C.dashF + .06), .035, SOFT); K.col[:] = T.hide; K.adapt(.0010, .016, .30); K.finish(car, .0008, .25, .25)
        car.box((0, yb, C.dashR + .075), (W, .050, .060), T.trim, T.trimcol, r=.008); z = C.dashR + .015
        car.tube([(-W, yb + .052, z), (0, yb + .052, z - .003), (W, yb + .052, z)], .0028, BRUSHED, T.metal, n=6); car.tube([(-W, yb - .052, z), (0, yb - .052, z - .003), (W, yb - .052, z)], .0028, BRUSHED, T.metal, n=6)
        car.tube([(-W + .02, C.dashY - .018, C.dashR + .016), (0, C.dashY - .016, C.dashR + .013), (W - .02, C.dashY - .018, C.dashR + .016)], .0014, STITCH, T.stitch, n=4)
        if T.ambient: car.tube([(-W, yb + .058, z - .004), (0, yb + .058, z - .006), (W, yb + .058, z - .004)], .0025, AMBIENT, T.ambient, n=5)
        for v in vents:
            if abs(v - C.x) < .20 and T.dials != 'screen': continue
            if round_:
                c = (v, yb, z); car.lathe([(-.016, .034), (.006, .040), (.010, .045), (.006, .049), (-.004, .049)], 28, BRUSHED, T.metal, c, (0, 0, -1)); car.disc((v, yb, z - .004 + .010), (0, 0, -1), .036, UNDER, (.02, .02, .02), 20); car.lathe([(.002, .008), (.010, .007), (.011, .0001)], 12, BRUSHED, T.metal, c, (0, 0, -1))
                for i in range(6): a = i * math.pi / 3; d = A(math.cos(a), math.sin(a), 0); car.box(A(*c) + d * .022 + (0, 0, .000), (.015, .0012, .006), PLASTIC, axes=[d, np.cross(A(0, 0, 1), d), (0, 0, 1)], r=.0005)
            else:
                car.box((v, yb, z - .001), (.074, .031, .003), BRUSHED, T.metal); car.box((v, yb, z - .004), (.069, .026, .003), UNDER, (.012, .012, .012))
                for k in range(-2, 3): car.box((v, yb + k * .0095, z - .009), (.067, .0012, .006), PLASTIC, r=.0005)
                car.box((v + .02, yb, z - .012), (.004, .008, .006), BRUSHED, T.metal)
    def plate(c, w, h, part, col, tilt=.10, back=.010): # a display: glass towards the driver, thin case behind
        n = unit(A(0, math.sin(tilt), -math.cos(tilt))); u = A(-1, 0, 0); v = np.cross(n, u); v = v if v[1] > 0 else -v; c = A(*c); car.box(c - n * back, (w + .006, h + .006, back - .001), PLASTIC, axes=[u, v, n], r=.004); P = [c - u * -w * -1 - v * h, c + u * w - v * h, c + u * w + v * h, c - u * w + v * h]; car.add(P, [n] * 4, [(0, 1, 2), (0, 2, 3)] if np.cross(P[1] - P[0], P[2] - P[0]) @ n > 0 else [(0, 2, 1), (0, 3, 2)], part, col, [(1, 0), (0, 0), (0, 1), (1, 1)]) # x points to the right with z ahead: seen from the seat u runs to the left
    if lod == 0:
        z = C.dashR + .010
        if T.dials != 'screen': car.box((C.x, C.dashY - .085, C.dashR + .050), (.205, .062, .012), PLASTIC)
        if T.dials == 'round': # five real dials in a row under a hood, the big one in the middle
            for dx, r, k in ((0, .056, DIAL_REV), (-.105, .044, DIAL_V), (.105, .044, DIAL_BOOST), (-.180, .031, DIAL_STILL), (.180, .031, DIAL_STILL)):
                c = A(C.x + dx, C.dashY - .080 + (r - .044) * .6, z - .006 + dx * dx * .3); tilt = (0, .20, -1); car.lathe([(-.05, r + .004), (.004, r + .004), (.007, r + .001), (.002, r - .002)], 32, BRUSHED, T.metal, c, tilt); car.disc(c, tilt, r, k, T.dialcol, 32)
        else: plate((C.x, C.dashY - .072, z - .010), .165, .070, DIALS if T.dials == 'big' else DIALS2, T.dialcol, .12)
        w, h = T.screen
        if w: plate((0, C.dashY - .095 if T.screenpos == 'dash' else C.dashY - .020, C.dashR - (.005 if T.screenpos == 'dash' else .055)), w, h, SCREEN, (1, 1, 1), .10)
        if T.toggles:
            y = C.dashY - .212; car.box((0, y, C.dashR + .004), (.135, .024, .006), BRUSHED, T.metal)
            for i in range(-2, 3): car.lathe([(0, .008), (.004, .008), (.005, .005)], 12, CHROME, at=(i * .046, y, C.dashR - .002), axis=(0, 0, -1)); car.tube([(i * .046, y, C.dashR - .004), (i * .046, y - .010, C.dashR - .024)], [.0028, .0045], CHROME, n=8)
        else:
            y = C.dashY - .212; car.box((0, y, C.dashR + .006), (.125, .011, .006), PLASTIC); [car.box((i * .034, y, C.dashR - .002), (.013, .006, .003), BRUSHED, T.metal) for i in range(-3, 4)]
    # console between the seats
    z0, z1 = C.hipS - .22, C.dashR + .08; h = C.hipY - .05 + T.console; car.box((0, (fl + h) / 2, (z0 + z1) / 2), (.105, (h - fl) / 2, (z1 - z0) / 2), LEATHER, T.hide, r=.02)
    if lod == 0:
        car.box((0, h + .001, (C.hipS + .22 + z1) / 2), (.078, .004, (z1 - C.hipS - .22) / 2 - .01), T.trim, T.trimcol); car.box((0, h + .035, C.hipS - .03), (.088, .034, .17), LEATHER, T.hide, r=.026)
        for sg in (1, -1): car.tube([(sg * .090, h + .004, z0 + .02), (sg * .092, h + .005, (z0 + z1) / 2), (sg * .090, h + .004, z1 - .02)], .0014, STITCH, T.stitch, n=4); car.tube([(sg * .066, h + .0695, C.hipS - .19), (sg * .066, h + .0705, C.hipS + .13)], .0013, STITCH, T.stitch, n=4)
        g = A(0, h, C.hipS + .36)
        if T.gear == 'stick': car.box(g + (0, .006, 0), (.050, .005, .050), BRUSHED, T.metal); car.lathe([(0, .042), (.03, .030), (.06, .016), (.066, .010)], 14, SUEDE, (.03, .03, .032), g + (0, .008, 0), (0, 1, 0)); car.tube([g + (0, .06, 0), g + (0, .115, -.008)], .0062, CHROME, n=10); car.lathe([(-.026, .010), (-.018, .019), (-.004, .0245), (.012, .023), (.021, .013), (.024, .0001)], 20, BRUSHED, T.metal, g + (0, .140, -.010), (0, 1, 0))
        else: car.box(g + (0, .022, 0), (.021, .020, .034), PLASTIC, r=.012); car.box(g + (0, .043, .004), (.015, .003, .022), BRUSHED, T.metal); car.lathe([(0, .026), (.012, .026), (.015, .023), (.015, .0001)], 24, BRUSHED, T.metal, g + (0, .003, -.105), (0, 1, 0))
        for k in (-1, 1): car.lathe([(-.05, .034), (.004, .036), (.006, .039), (.003, .042)], 22, BRUSHED, T.metal, (k * .0 + .0, h + .002, C.hipS + .225 + (k + 1) * 0), (0, 1, 0)) if k > 0 and T.gear != 'stick' else None
    # doors
    a, b = C.dashF - .05, C.hipS - .28; m = (a + b) / 2; hl = (a - b) / 2; X = C.width
    for sg in (1, -1):
        car.box((sg * (X + .045), (fl + C.belt) / 2 - .01, m), (.030, (C.belt - fl) / 2 - .015, hl), LEATHER, T.hide, r=.02); car.box((sg * (X + .045), (fl + C.belt) / 2, (b + C.back) / 2), (.03, (C.belt - fl) / 2, abs(b - C.back) / 2), LEATHER, T.hide)
        if lod: continue
        car.box((sg * (X + .012), C.belt - .115, m + .02), (.006, .030, hl - .05), T.trim, T.trimcol, r=.005); car.box((sg * (X - .015), C.belt - .275, m - .06), (.040, .024, .27), LEATHER, T.hide, r=.020); car.box((sg * (X + .010), C.belt - .20, m - .06), (.006, .040, .27), T.insert, T.insertcol, r=.004)
        for q, r in ((A(sg * (X + .013), C.belt - .149, 0), .0013), (A(sg * (X + .013), C.belt - .081, 0), .0013)): car.tube([q + (0, 0, a - .06), q + (0, 0, m), q + (0, 0, b + .06)], r, STITCH, T.stitch, n=4)
        car.tube([(sg * (X + .004), C.belt - .125, m + .17), (sg * (X - .020), C.belt - .132, m + .15), (sg * (X - .026), C.belt - .205, m + .10), (sg * (X - .018), C.belt - .262, m + .07)], [.010, .011, .011, .010], BRUSHED, T.metal, n=10); car.box((sg * (X + .002), C.belt - .095, m + .24), (.006, .010, .040), CHROME)
        for i in range(3): car.box((sg * (X - .030 + i * .0), C.belt - .247, m + .02 + i * .032), (.010, .003, .011), PLASTIC)
        c = (sg * (X + .014), fl + .22, a - .22); car.lathe([(0, .086), (.006, .084), (.007, .080)], 32, BRUSHED, T.metal, c, (-sg, 0, 0)); car.disc((sg * (X + .009), fl + .22, a - .22), (-sg, 0, 0), .080, HONEY, (1, 1, 1), 28)
        p = [(sg * (X + .03), C.belt + .12, C.hipS - .42), (sg * (X + .005), C.belt - .1, C.hipS - .36), (sg * (X - .0), fl + .15, C.hipS - .28)]; car.tube(p, .022, BELT, (.03, .03, .032), n=6, flat=.08, up=(0, 0, 1))
    S_ = C.dashF - .02 + np.linspace(0, .30, 3 if lod else 5); X_ = np.linspace(0, W * .97, 3 if lod else 5) # the ledge from the dashboard to the foot of the windscreen, just below the body
    under = body.trace(TOP, np.array([(x, s) for s in S_ for x in X_]))[0][:, 1].reshape(len(S_), len(X_)) - .022
    car.loft([[(x, min(y, (C.dashY - .012) * (1 - i / (len(S_) - 1)) + under[-1][i_] * i / (len(S_) - 1)), s) for i_, (x, y) in enumerate(zip(X_, row))] for i, (s, row) in enumerate(zip(S_, under))][::-1], SOFT, T.hide, closed=False, mirror=True) # an open sheet, facing up
    s_ = np.linspace(a + .02, C.back + .05, 9 if lod == 0 else 5); w = body.trace(SIDE, np.stack([s_, s_ * 0 + C.belt - .03], 1))[0][:, 0] - .022; k = np.minimum(X + .012, w - .03) # the top of the door, up to the glass
    car.loft([[(p, C.belt - .075, s) , (p, C.belt - .035, s), (p + .012, C.belt - .018, s), (q, C.belt - .012, s), (q, C.belt - .075, s)] for p, q, s in zip(k, w, s_)], SOFT, T.hide, mirror=True)
    if C.shelf: # what covers the engine or the boot below the rear window
        y, z = C.shelf; w = .60; car.flatfaces([(-w, C.belt - .02, C.back), (w, C.belt - .02, C.back), (w, y, z), (-w, y, z)], [(0, 1, 2, 3)], CARPET, T.carpet)
    if lod: glass_mirror(car, A(C.mirror[0], C.headY + C.mirror[1], C.mirror[2]), C.eye, A(0, -.05, -1), (.118, .033), 2.0, .34, .020, .86); return
    # pedals, foot rest, visors, mirror
    for dx, w in ((.11, .024), (0, .032), (-.13, .032)):
        c = A(C.x + dx, fl + .13, C.dashR + .20); ax = [(1, 0, 0), (0, .85, .52), (0, -.52, .85)]; car.box(c, (w, .050 if dx else .036, .005), BRUSHED, T.metal, axes=ax); car.tube([c, c + (0, .17, .08)], .007, PLASTIC, n=6); [car.box(c + A(0, .85, .52) * k * .017 - A(0, -.52, .85) * .006, (w * .75, .0035, .002), PLASTIC, axes=ax, r=.001) for k in ((-2, -1, 0, 1, 2) if dx else (-1, 0, 1))]
    c = A(C.mirror[0], C.headY + C.mirror[1], C.mirror[2]); glass_mirror(car, c, C.eye, A(0, -.05, -1), (.118, .033), 2.0, .34, .020, .86); car.tube([c + (0, .015, .022), c + (0, .075, .055)], [.008, .012], PLASTIC, n=8)
def steering(lod, T, R=.178): # in the plane of the rim, which looks back at the driver (+z of the engine, -s); hub at the origin
    c = Car(lod); c.inside = True; a = np.linspace(0, 2 * math.pi, 41)[:-1]; flat = T.seat == 'bucket'; y = np.sin(a); y = np.maximum(y, -.86) if flat else y; ring = np.stack([np.cos(a) * R, y * R, 0 * a], 1); c.tube(ring, .0150, SUEDE if T.insert == SUEDE else LEATHER, (.035, .035, .037), n=10, closed=True)
    inner = ring * (1 - .0135 / R) + (0, 0, -.007); c.tube(inner, .0012, STITCH, T.stitch, n=4, closed=True); c.box((0, R, 0), (.011, .0160, .0160), SUEDE, T.accent, r=.012)
    for t in ((.10, math.pi - .10, -math.pi / 2) if not flat else (.05, math.pi - .05, -math.pi / 2 - .35, -math.pi / 2 + .35)):
        d = A(math.cos(t), math.sin(t), 0); w = np.cross(A(0, 0, 1), d)
        for sg in (-1, 1): c.box(d * .108 + w * sg * .0125 + (0, 0, .004), (.060, .0055, .0035), BRUSHED, T.metal, axes=[d, w, (0, 0, 1)])
        c.box(d * .108 + (0, 0, .008), (.056, .0125, .003), PLASTIC, axes=[d, w, (0, 0, 1)]); c.box(d * .066 + (0, 0, .001), (.018, .020, .004), BRUSHED, T.metal, axes=[d, w, (0, 0, 1)])
    c.lathe([(-.055, .036), (-.03, .050), (-.004, .056), (.010, .050), (.016, .030), (.017, .0001)], 28, LEATHER, T.hide, (0, 0, 0), (0, 0, -1)); 
    for sg in (1, -1): c.box((sg * .085, .035, .030), (.030, .012, .003), BRUSHED, T.metal, axes=[(1, sg * .3, 0), (-sg * .3, 1, 0), (0, 0, 1)])
    return c
