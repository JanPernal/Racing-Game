# RAIJIN V8: super SUV with a coupe roof, all edges and hexagons.
from kit import *
from cabin import *
S = Sheet(.0047658, 540.25, 426, None, None); WB = 1.45, 1.45; R = .392; TRACK = .812, .798; colour = (.80, .50, .012)
def facet(*px): # convex outline from sheet pixels as a distance: cheap enough for the body itself, and the same line can then be cut
    P = A(*[((S.mid - x) * S.k, (S.g - y) * S.k) for x, y in px]); e = np.roll(P, -1, 0) - P; n = unit(np.stack([e[:, 1], -e[:, 0]], 1)); n = n if ((P.mean(0) - P[0]) @ n[0]) < 0 else -n; d = (n * P).sum(1)
    def f(s, y):
        o = n[0, 0] * s + n[0, 1] * y - d[0]
        for a, b in zip(n[1:], d[1:]): o = np.maximum(o, a[0] * s + a[1] * y - b)
        return o
    return f
clad = facet((131, 352), (131, 313), (172, 249), (205, 239), (288, 233), (345, 300), (347, 326), (333, 352)), facet((752, 352), (741, 318), (743, 297), (783, 242), (802, 237), (899, 227), (950, 281), (951, 305), (940, 352))
crease = spl((-2.2, 1.06), (-1.5, 1.065), (-.9, 1.045), (-.2, .975), (.86, .905), (1.3, .87)); low_ = spl((-1.2, .52), (-.52, .612), (.3, .555), (.9, .49), (1.3, .46))
def flank(s, y): # shoulder line with a cut under it, a folded lower door and raised arch cladding
    m = ss(1.15, .75, s) * ss(-2.0, -1.0, s); a = crease(s) - y; b = low_(s) - y; o = -.013 * ss(-.002, .012, a) * (1 - ss(.012, .20, a)) * m + (.026 * ss(-.010, .012, b) - .016 * ss(-.22, -.01, b)) * ss(1.25, .85, s) * ss(-1.3, -.8, s)
    return (o if body.fine else 0) + .017 * np.maximum(ss(-.001, -.018, clad[0](s, y)), ss(-.001, -.018, clad[1](s, y)))
def deck(x, s): # bonnet: raised middle, a trough and a ridge that runs to the pillar
    a = np.interp(s, (1.0, 2.2), (.52, .25)); b = np.interp(s, (1.0, 2.3), (.86, .44)); t = np.clip((x - a) / (b - a), 0, 1.3); return ss(.92, 1.30, s) * (.014 * ss(.03, -.02, x - a) * ss(2.15, 1.75, s) + .026 * np.where(t < 1, t ** 3, 1) * ss(2.3, 1.7, s) - .006)
def niche(x, y): return np.maximum(np.maximum(y - .890, .700 - y), x - .44 - (.890 - y) * 1.05) # field for the number plate
def tip(x): return -2.165 + .36 * np.maximum(x - .56, 0) # where the exhaust housings end
def extra(d, q): # the field is set back into the tailgate; the corners of the rear bumper carry the exhausts
    x, y, s = q[..., 0], q[..., 1], q[..., 2]; d = smax(d, -smax(niche(x, y), s - body.tail(y) - body.sweepR(x) - .022, .012), .008) if body.fine > 1 else d
    return smin(d, smax(box(q, A(.70, .375, -1.95), A(.170, .125, .30), .03), (tip(x) - s) * .94, .02), .03)
body = Body(fine=2, wbF=WB[0], wbR=WB[1], R=R, arch=.440, yw=.66, up=.52, low=.16, crown=.03, lip=0, flank=flank, deck=deck, extra=extra, kside=.10, kend=.035, kbot=.03, kcab=.035, kroof=.10,
    bonnet=spl((-2.3, 1.165), (-2.0, 1.19), (0, 1.17), (.9, 1.14), (1.1, 1.130), (1.3, 1.113), (1.5, 1.093), (1.7, 1.060), (1.9, 1.016), (2.0, .985), (2.1, .945), (2.2, .895), (2.3, .820), (2.4, .71)),
    wing=spl((-2.3, 1.15), (-2.0, 1.19), (-1.5, 1.215), (-1.1, 1.205), (-.4, 1.170), (0, 1.150), (.5, 1.128), (.9, 1.108), (1.2, 1.075), (1.5, 1.045), (1.8, .985), (2.0, .925), (2.2, .84), (2.4, .71)), x0=.40, x1=.84,
    wide=spl((-2.3, .80), (-2.0, .875), (-1.8, .920), (-1.6, .942), (-1.35, .948), (-1.1, .938), (-.7, .905), (0, .902), (.6, .906), (.9, .918), (1.15, .932), (1.45, .936), (1.7, .926), (2.0, .885), (2.2, .83), (2.4, .76)),
    bottom=spl((-2.3, .38), (-2.0, .285), (-1.8, .21), (-1.0, .20), (0, .205), (1.0, .186), (1.8, .172), (2.2, .205), (2.42, .245)), nose=spl((.2, 2.40), (.28, 2.425), (.36, 2.385), (.5, 2.375), (.62, 2.355), (.70, 2.385), (.78, 2.36), (.9, 2.30), (1.0, 2.2)), tail=spl((.2, -1.98), (.34, -2.185), (.50, -2.248), (.64, -2.258), (.72, -2.222), (.86, -2.215), (.93, -2.225), (1.02, -2.19), (1.12, -2.185), (1.17, -2.21), (1.26, -2.0)),
    sweepF=spl((0, 0), (.13, .012), (.35, .045), (.52, .105), (.69, .200), (.80, .30), (.86, .41), (.95, .60)), sweepR=spl((0, 0), (.25, .015), (.44, .055), (.66, .155), (.765, .255), (.83, .355), (.90, .49), (.97, .68)),
    roof=spl((-2.25, 1.13), (-2.05, 1.222), (-1.81, 1.322), (-1.62, 1.396), (-1.43, 1.458), (-1.2, 1.503), (-1.0, 1.527), (-.8, 1.545), (-.5, 1.560), (-.2, 1.565), (0, 1.560), (.15, 1.543), (.3, 1.506), (.4, 1.463), (.6, 1.363), (.8, 1.252), (1.0, 1.135), (1.2, 1.02)),
    cab=spl((-2.2, .60), (-1.9, .665), (-1.5, .725), (-1.0, .765), (-.4, .785), (.3, .79), (.9, .775), (1.1, .76)), belt=1.15, lean=.60, lean2=.35, rcrown=.10, cabf=1.2, cabe=-2.2, cabr=spl((.9, -1.60), (1.1, -1.86), (1.2, -2.05), (1.3, -2.2)))
box_ = (0, .10, -2.42), (1.05, 1.62, 2.52)
C = Cabin(.37, -.22, .545, -.36, 1.255, .93, .40, 1.090, .725, 1.125, -1.44, .285, .945, floor=.335, mirror=(0, .085, .50), shelf=(1.135, -2.0))
T = style(hide=(.040, .040, .043), stitch=(.75, .48, .03), accent=(.80, .50, .02), dials='twin', seat='sport', gear='', rear=True, console=.03)
def crest(k=1): # dark shield with a gold thunder beast: horned head and a bolt for a body
    o = A((-.024, .027), (0, .034), (.024, .027), (.025, -.004), (.013, -.025), (0, -.036), (-.013, -.025), (-.025, -.004))[::-1] * k; b = A((-.015, .020), (-.006, .010), (.004, .012), (.015, .021), (.011, .006), (.002, .002), (.010, -.004), (-.004, -.024), (-.002, -.007), (-.011, -.004), (-.006, .004))[::-1] * k; return [(o, ENAMEL, (.62, .42, .10)), (o * .86, ENAMEL, (.012, .012, .014)), (b, ENAMEL, (.75, .50, .10))]
def fr(*P): return outline(*[((1288 - p[0]) * .0044, (425 - p[1]) * .00475, *p[2:]) for p in P]) # front and rear of the sheet are seen from close by: what lies nearer appears wider, hence two scales
def rr(*P): return outline(*[((1289 - p[0]) * .0041, (912 - p[1]) * .00425, *p[2:]) for p in P])
# ---- helpers, also for x9.py
def on(K, V, *P): # corners given in the front, rear or side view, carried over into the oblique view V
    return outline(*[(*V.flat(K.ray(W, u, v)[0][None])[0], r) for W, u, v, r in P])
def path(K, L, off): return np.array([p + n * off for p, n in (K.ray(W, u, v) for W, u, v in L)]) # the same as a line above the skin
def folds(K, skin, F, w, who, on=(PAINT,), to=PAINT): # a crease of the body between F = 0 and F = -w: two strips of their own while the mesh is thinned out, so that their edges stay straight
    lod = 0 if K.fine < .04 else 1 if K.fine < .1 else 2; K.near(lambda p: np.where(who(p), F(p), 9), (.028, .06, .1)[lod]); m = lambda: who(K.mids()) & np.isin(K.part, on); L = [lambda p, k=k: F(p) + w * k for k in (0, .5, 1)]
    for f in L: K.cut(f, m())
    for f, h in zip(L, L[1:]):
        k = 400 + len(K.jobs); K.part[K.inside(f, m()) & ~K.inside(h)] = k; K.jobs.append((k, lambda w: K.part.__setitem__(w, to)))
        if to == PAINT: skin.append(k)
def done(c, K, q): # closes the cracks that cuts leave where they end inside the skin, before thinning can widen them; then the usual end
    nx, T, part = {}, [], []; E = rim_edges(K.T).tolist(); [nx.setdefault(a, set()).add(b) for a, b in E]
    for a, b in E:
        if b not in nx.get(a, ()): continue
        ways = [[a, b]]; L = None
        while ways and L is None: # the shortest way round, breadth first
            w = ways.pop(0); L = next((w for q in nx.get(w[-1], ()) if q == a), None); ways += [w + [q] for q in nx.get(w[-1], ()) if q not in w] if len(w) < 10 else []
        if L is None: continue
        [nx[u].discard(v) for u, v in zip(L, L[1:] + L[:1])]; T += [(L[0], L[i + 1], L[i]) for i in range(1, len(L) - 1)]; part += [K.part[(K.T == a).any(1) & (K.T == b).any(1)][0]] * (len(L) - 2)
    if T: K.T = np.vstack([K.T, T]); K.part = np.concatenate([K.part, part]); K.col = np.vstack([K.col, np.ones((len(T), 3))])
    K.thin(*q, rounds=150); K.finish(c, *q)
def collars(c, K): # soft edge of the lining round the windows
    c.inside = True
    for V, P, w in K.holes[:4]: q = outline(*(P[i] for i in range(0, len(P), 3)), r=0); q, n = K.trace(V, q[q[:, 0] > -.01] if V is not SIDE else q); c.tube(q - n * .022, .017, HEAD, LINING, n=5, closed=V is SIDE, mirror=True, up=n)
    c.inside = False
LINING = (.1, .1, .11)
def lining(c, K, y0, **k): lod, c.lod = c.lod, max(c.lod, 1); shell(c, K, y0, **k); c.lod = lod # smooth and mostly hidden: the middle level's mesh will do
def inside(c, C, T, K, b): # the cabin, with whatever would reach through the skin or into the rear wheel arches moved out of the way
    n = len(c.P); cabin(c, C, T, K)
    if c.lod < 2: # the shelf behind the bench reaches the sides, or the lamps shine in from behind
        c.inside = True; s = np.linspace(C.back + .25, C.shelf[1], 5); y = np.interp(-s, (-C.back, -C.shelf[1]), (C.belt - .02, C.shelf[0])) - .004; w = K.trace(SIDE, np.stack([s, y], 1))[0][:, 0] - .02; c.loft([[(.58, b, a), (d, b, a)] for a, b, d in zip(s, y, w)], CARPET, T.carpet, closed=False, mirror=True); c.inside = False
    for i in range(n, len(c.P)):
        p = np.array(c.P[i], float); x = np.abs(p[:, 0]); w = (np.hypot(p[:, 2] + b.wbR, p[:, 1] - b.R) < b.arch + .02) & (x > .50)
        if np.ptp(p[:, 0]) < .1: p[w, 1] = b.R + b.arch + .03 # side panels end above the arch
        else: p[w, 0] = np.sign(p[w, 0]) * .50
        d = b(p); o = d > -.012; p[o] -= grad(b, p[o]) * (d[o] + .012)[:, None] if o.any() else 0; c.P[i] = p
def overhead(c, b, s, x=.33): # lights and switches in the middle under the roof, visors left and right
    c.inside = True; y = float(b.roof(s)) - .052; c.box((0, y, s), (.105, .014, .060), HEAD, (.06, .06, .065), r=.010)
    for sg in (1, -1): c.box((sg * .062, y - .016, s), (.022, .003, .014), BULB, (.5, .45, .35)); c.box((sg * .012, y - .018, s), (.005, .006, .010), BRUSHED, (.55, .55, .56)); c.box((sg * x, y - .012, s + .05), (.165, .008, .070), HEAD, (.09, .09, .095), axes=[(1, 0, 0), (0, .97, .25), (0, -.25, .97)], r=.007)
    c.inside = False
def spoke(c, X, st, cols): # stations: radius, angle, width, how far forward of the plane X; colours of the face and of the sides
    Q = np.array([[A(X + x - d, 0, 0) + q * A(0, math.cos(a), math.sin(a)) + k * b * A(0, -math.sin(a), math.cos(a)) for k, d in ((-.5, .034), (-.5, .007), (-.27, 0), (.27, 0), (.5, .007), (.5, .034))] for q, a, b, x in st])
    for i in range(len(Q) - 1):
        for j in range(5): c.flatfaces([Q[i, j], Q[i + 1, j], Q[i + 1, j + 1], Q[i, j + 1]], [(3, 2, 1, 0)], RIMC, cols[0 if j == 2 else 1])
# ---- the car
def mirror_(c): # door mirror in facets, with a folded underside
    o = A(.940, 1.200, .56); foot = A(.80, 1.120, .60)
    def f(p): x = p - o; d = box(x, 0, A(.112, .064, .085), .016); d = smax(d, x[..., 0] * .55 + x[..., 1] * .83 - .072, .012); d = smax(d, x[..., 0] * .45 - x[..., 1] * .89 - .068, .012); d = smax(d, x[..., 2] * .80 + x[..., 0] * .52 - .066, .015); return smax(d, x[..., 2] * .85 - x[..., 1] * .52 - .070, .015)
    if c.lod == 2: c.box(o, (.10, .055, .07), CARBON, mirror=True); return
    k = Skin(f, o - .14, o + .14, (.022, .034)[c.lod], CARBON); k.adapt(.0012, .012, .35) if c.lod == 0 else None; k.thin((.0008, .003)[c.lod], .2, .3); n0 = len(c.P); k.to(c); [l.append(v) for l, v in ((c.P, c.P[n0] * (-1, 1, 1)), (c.N, c.N[n0] * (-1, 1, 1)), (c.T, c.T[n0][:, ::-1] + len(k.P)), (c.M, c.M[n0]), (c.C, c.C[n0]), (c.U, c.U[n0]))]; c.n += len(k.P)
    c.tube([foot, foot * .4 + (o - (0, .055, 0)) * .6, o - (0, .040, 0)], [.022, .018, .022], PLASTIC, flat=1.9, mirror=True, up=(0, 0, 1))
    for sg in (1, -1): glass_mirror(c, (o - (0, 0, .090)) * (sg, 1, 1), C.eye, A(sg * .10, -.05, -1), A(.094, .050), 1.4, .55, 0)
def trim_(c): # what only this cabin has: hexagons, the covered starter, lights and visors under the roof
    c.inside = True; y = C.hipY - .05 + T.console; z = C.dashR - .012; hx = lambda r, k=1: [(r * k * math.cos(i * math.pi / 3), r * math.sin(i * math.pi / 3)) for i in range(6)]
    c.tube([(a, C.dashY - .095 + b, z) for a, b in ((-.150, 0), (-.122, .074), (.122, .074), (.150, 0), (.122, -.074), (-.122, -.074))], .0045, BRUSHED, T.metal, n=6, closed=True)
    for i, s in enumerate((-.17, -.09, -.01, .07)): c.tube([(a, y + .0705, C.hipS - .03 + s * .9 + b) for a, b in hx(.042)], .0012, STITCH, T.stitch, n=4, closed=True)
    s = C.hipS + .46; c.box((0, y + .010, s), (.052, .008, .046), BRUSHED, T.metal); c.lathe([(0, .019), (.012, .019), (.015, .016), (.015, .0001)], 18, ENAMEL, (.35, .01, .01), (0, y + .016, s), (0, 1, 0)); c.box((0, y + .046, s + .034), (.026, .028, .004), ENAMEL, (.55, .02, .015), axes=[(1, 0, 0), (0, .85, .5), (0, -.5, .85)])
    for sg in (1, -1): c.lathe([(0, .012), (.018, .011), (.020, .008), (.020, .0001)], 6, BRUSHED, T.metal, (sg * .034, y + .004, s + .075), (0, 1, 0), smooth=False)
    c.inside = False
def make(lod):
    body.fine = 2 - lod; c = Car(lod); K = Skin(body, (-1.05, *box_[0][1:]), box_[1], (.050, .072, .12)[lod], fine=(.028, .06, .12)[lod]); hi = lod == 0; K.adapt((.0007, .003, .010)[lod], (.016, .04, .09)[lod], (.16, .30, .6)[lod], lambda p: (p[:, 1] > .2) & (np.minimum(np.hypot(p[:, 2] - WB[0], p[:, 1] - R), np.hypot(p[:, 2] + WB[1], p[:, 1] - R)) > .40))
    back = lambda q: q[:, 2] < -1.75
    # folds: strips of their own while the mesh is thinned out, so that their edges stay straight
    high = lambda p: np.abs(p[..., 0]) > .5; skin = [PAINT]; fold = lambda *a: folds(K, skin, *a)
    if lod < 2:
        flank_ = lambda p: high(p) & (np.abs(p[..., 2]) < 1.12) & (p[..., 1] < 1.10); top_ = lambda p: (p[..., 1] > .8) & (p[..., 2] > 1.02) & (p[..., 2] < 2.06)
        fold(lambda p: p[..., 1] - crease(p[..., 2]) - .002, .014, flank_); fold(lambda p: p[..., 1] - low_(p[..., 2]) - .010, .022, flank_)
        fold(lambda p: np.abs(p[..., 0]) - np.interp(p[..., 2], (1.0, 2.3), (.86, .44)), .02, top_); fold(lambda p: np.abs(p[..., 0]) - np.interp(p[..., 2], (1.0, 2.2), (.52, .25)) - .03, .05, top_)
        fold(lambda p: niche(np.abs(p[..., 0]), p[..., 1]) - .006, .014, lambda p: p[..., 2] < -2.02)
    for f in clad:
        F = lambda p, f=f: f(p[..., 2], p[..., 1]); K.area(SIDE, F, PLASTIC, where=high, on=skin)
        if lod < 2: fold(F, .019, high, (PLASTIC,), PLASTIC)
    # windows
    dlo = S.side((371, 193, .01), (420, 163, .1), (470, 132, .2), (505, 117, .2), (560, 112, .3), (640, 113, .3), (720, 120, .3), (800, 134, .1), (844, 157, .015), (800, 169, .1), (700, 177, .3), (560, 185, .3), (430, 191, .1)); glass = pane(c, K, SIDE, dlo, rim=.014, frame=.012)
    for x, y, k, w in ((602, 150, .16, .046), (768, 150, -.62, .014)): pil = lambda p: np.abs(p[..., 2] - (S.mid - x) * S.k + (p[..., 1] - (S.g - y) * S.k) * k) - w; K.cut(pil, K.part == glass); K.part[(K.part == glass) & K.inside(pil)] = BLACK
    pane(c, K, FRONT, outline((-.735, 1.150, .03), (-.555, 1.472, .06), (0, 1.505, .5), (.555, 1.472, .06), (.735, 1.150, .03), (0, 1.165, .6)), rim=.035, where=lambda q: (q[:, 2] > .1) & (q[:, 2] < 1.15), deep=.06)
    pane(c, K, BACK, outline((-.60, 1.232, .04), (-.535, 1.40, .05), (-.40, 1.452, .06), (.40, 1.452, .06), (.535, 1.40, .05), (.60, 1.232, .04), (.40, 1.222, .1), (-.40, 1.222, .1)), rim=.028, where=lambda q: (q[:, 2] < -1.2) & (q[:, 2] > -2.12), face=.05, deep=.06)
    if lod < 2: pane(c, K, TOP, outline((-.47, .13, .06), (.47, .13, .06), (.45, -1.08, .06), (-.45, -1.08, .06)), part=TINT, rim=.05, where=lambda q: q[:, 1] > 1.40)
    # lamps
    hd = View(.42, .34, .84); lens = on(K, hd, (FRONT, .438, .850, .004), (FRONT, .505, .782, .02), (FRONT, .64, .775, .02), (FRONT, .715, .757, .012), (FRONT, .79, .765, .03), (SIDE, 1.90, .845, .04), (SIDE, 1.72, .975, .004), (SIDE, 1.93, .945, .02)); hollow(c, K, hd, lens, -hd.d * .05, BLACK, BLACK, LENS, rim=.006, rimpart=BLACK, face=.05)
    v0 = [(FRONT, .485, .800), (FRONT, .60, .795), (FRONT, .705, .795)]; v1 = [(FRONT, .705, .795), (FRONT, .765, .845), (SIDE, 1.87, .930)]; v2 = [(FRONT, .705, .795), (FRONT, .755, .772)]
    for L, r in ((v0, .010), (v1, .013), (v2, .010)): c.tube(path(K, L, -.014 if lod < 2 else .004), r, DRL, n=6, flat=.7, mirror=True)
    if lod < 2:
        for i, (x, y) in enumerate(((.545, .842), (.625, .860), (.700, .880))): p, n = K.ray(FRONT, x, y); o = p - hd.d * .042; c.box(o, (.034, .022, .014), CHROME, axes=[hd.u, hd.v, hd.d], mirror=True); c.disc(o + hd.d * .015, hd.d, .017, BULB, seg=16, dome=.007, mirror=True)
        c.tube(path(K, [(FRONT, .50, .838), (FRONT, .60, .866), (FRONT, .72, .905)], -.012), .0035, BLINK, n=5, mirror=True)
    # face: one dark field from cheek to cheek, a painted band folded under it, the lower mouth
    mouth = fr((1300, 277, 0), (1202, 278, .02), (1186, 281, .02), (1112, 275, .02), (1102, 285, .02), (1089, 333, .015), (1101, 355, .01), (1143, 355, .01), (1192, 311, .015), (1300, 311, 0)); hollow(c, K, FRONT, mouth, (0, 0, -.085), PLASTIC, HONEY, face=.02, where=lambda q: q[:, 2] > 1.7)
    lower = fr((1300, 317, 0), (1202, 317, .01), (1155, 361, .01), (1160, 369, .01), (1300, 369, 0)); hollow(c, K, FRONT, lower, (0, 0, -.06), PLASTIC, HONEY, face=.1, where=lambda q: q[:, 2] > 1.7)
    cut_ = lambda p: p[..., 1] - .300; K.cut(cut_, K.mids()[:, 2] > 1.6); K.part[K.inside(cut_) & (K.mids()[:, 2] > 1.6) & np.isin(K.part, skin)] = PLASTIC
    if lod < 2:
        g = lambda *P: [((1288 - x) * .0044, (425 - y) * .00475) for x, y in P]
        for P in (g((1106, 286), (1182, 291)), g((1117, 302), (1141, 303), (1146, 311), (1186, 313)), g((1146, 311), (1138, 316), (1109, 316)), g((1106, 323), (1131, 323), (1137, 333), (1164, 334)), g((1137, 333), (1127, 341), (1099, 341)), g((1184, 291), (1196, 285), (1204, 294), (1229, 295), (1236, 304), (1272, 304)), g((1229, 295), (1238, 288), (1272, 288)), g((1204, 294), (1192, 304)), g((1238, 288), (1231, 280))):
            q, n = K.trace(FRONT, [A(*a) * (1 - t) + A(*b) * t for a, b in zip(P, P[1:]) for t in ((0, .5) if hi else (0,))] + [P[-1]], -.026); c.tube(q, .0055, BLACK, n=5, mirror=True, up=n)
        for y, h, x in ((.462, .040, .385), (.375, .006, .47), (.340, .006, .52)): z = float(K.ray(FRONT, 0, y)[0][2]) - .035; c.flatfaces([(-x - .06, y - h, z), (x + .06, y - h, z), (x, y + h, z), (-x, y + h, z), (x, y + h, z - .05), (-x, y + h, z - .05)], [(0, 1, 2, 3), (3, 2, 4, 5)], BLACK)
        for a, b, r in ((*g((1183, 283), (1200, 311)), .018), (*g((1106, 284), (1095, 333)), .014), (*g((1095, 333), (1104, 352)), .014)): bar(c, K, FRONT, a, b, r, PLASTIC, 5, -.012, flat=.7)
    if hi: c.lathe([(0, .030), (.010, .030), (.014, .024), (.010, .016), (.012, .0001)], 6, BLACK, at=(0, .617, 2.335), axis=(0, 0, 1), smooth=False); c.lathe([(.012, .012), (.016, .008), (.017, .0001)], 14, LENS, at=(0, .617, 2.335), axis=(0, 0, 1))
    # tail: a dark band from lamp to lamp with a forked light in each end
    band = rr((1300, 642, 0), (1118, 648, .02), (1101, 650, .02), (1084, 666, .02), (1098, 687, .02), (1133, 687, .03), (1138, 682, .03), (1300, 682, 0)); K.area(BACK, band, BLACK, sink=.004, where=back, face=.03)
    arm = rr((1107, 653, .001), (1113, 653, .001), (1120, 660, .002), (1197, 660, .001), (1190, 664, .002), (1120, 665, .002), (1108, 685, .001), (1101, 685, .001), (1113, 663, .002)); K.area(BACK, arm, TAIL, on=(BLACK,), where=back, face=.03, fine=.028)
    for px, part in (((1126, 669, 1160, 674), BRAKE), ((1126, 677, 1141, 681), REVERSE), ((1088, 662, 1104, 667), BLINK)): a, b, d, e = px; K.area(BACK, rr((a, b, .002), (d, b, .002), (d - 2, e, .002), (a - 2, e, .002)), part, on=(BLACK,), where=back, face=.03) if lod < 2 else None
    # lower edges in black: rear bumper, sills, chin
    for F, w in ((lambda p: p[..., 1] - np.interp(-p[..., 2], (1.90, 2.11), (.528, .645)), lambda m: m[:, 2] < -1.7), (lambda p: p[..., 1] - np.interp(p[..., 2], (-1.0, -.76, -.50, .66, .86), (.41, .443, .472, .405, .353)), lambda m: np.abs(m[:, 2]) < 1.15)): K.cut(F, w(K.mids())); K.part[K.inside(F) & w(K.mids()) & np.isin(K.part, skin)] = PLASTIC
    K.area(BACK, rr((1097, 777, .004), (1168, 774, .004), (1163, 784, .004), (1093, 786, .004)), REDLENS, on=(PLASTIC,), where=back, face=.03)
    if lod < 2:
        hollow(c, K, BACK, rr((1300, 775, 0), (1194, 775, .01), (1183, 789, .01), (1300, 789, 0)), (0, 0, .04), PLASTIC, HONEY, on=(PLASTIC,), where=back, face=.03)
        hollow(c, K, BACK, outline((.565, .400, .012), (.595, .425, .015), (.775, .425, .015), (.815, .385, .02), (.815, .275, .015), (.575, .275, .015)), (0, 0, .10), PLASTIC, UNDER, on=(PLASTIC,), where=back, face=.03)
        hollow(c, K, BACK, rr((1300, 798, 0), (1190, 798, .015), (1168, 822, .015), (1160, 848, .015), (1300, 848, 0)), (0, 0, .07), PLASTIC, PLASTIC, on=(PLASTIC,), where=back, face=.03)
        for x in (.09, .24, .385): c.flatfaces([(x - .006, .48, -2.16), (x + .006, .48, -2.16), (x + .010, .30, -2.225), (x - .010, .30, -2.225), (x - .010, .25, -2.02), (x + .010, .25, -2.02)], [(0, 1, 2, 3), (3, 2, 5, 4), (1, 5, 2), (0, 3, 4)], PLASTIC, mirror=True)
        hollow(c, K, BACK, rr((1101, 709, .004), (1105, 709, .004), (1093, 750, .004), (1088, 750, .004)), (0, 0, .04), PLASTIC, UNDER, on=skin, where=back, face=.03)
        plate(c, .795, min(-2.214, *(K.ray(BACK, .1, .795 + k)[0][2] - .008 for k in (-.08, 0, .08))))
    for x in (.632, .748):
        z = tip(x) - .012; ring = lambda k, s: np.stack([x + (q := oval((0, 0), .049 * k, .046 * k, p=4, n=(24, 12, 8)[lod]))[:, 0], .345 + q[:, 1], s + .30 * q[:, 0]], 1); c.loft([ring(1, z + .10), ring(1.04, z + .012), ring(1.0, z), ring(.93, z + .008), ring(.90, z + .10)], CHROME, caps=False, mirror=True); c.loft([ring(.91, z + .085), ring(.91, z + .090)], UNDER, mirror=True)
    # doors, bonnet, tailgate
    side = lambda P: (lambda p: p[..., 2] - np.interp(-p[..., 1], [(y - S.g) * S.k for _, y in P], [(S.mid - x) * S.k for x, _ in P]))
    if lod < 2:
        g = (.0045, .008)[lod]; body_ = (*skin, PLASTIC)
        for P in (((371, 193), (361, 225), (359, 260), (359, 340), (363, 380)), ((598, 182), (588, 225), (581, 290), (580, 350), (583, 380)), ((787, 171), (817, 193), (815, 230), (809, 255))): x = S.mid - P[1][0]; K.groove(SIDE, side(P), g, on=body_, where=lambda q, x=x, lo=(S.g - P[-1][1]) * S.k, up=(S.g - P[0][1]) * S.k + .01: (np.abs(q[:, 2] - x * S.k) < .2) & (q[:, 1] > lo) & (q[:, 1] < up) & high(q))
        K.groove(TOP, outline((.40, 2.215, .06), (.84, 1.86, .06), (.862, 1.23, .1), (.775, .95, 0), (-.775, .95, 0), (-.862, 1.23, .1), (-.84, 1.86, .06), (-.40, 2.215, .06), (-.22, 2.25, .03), (0, 2.215, .05), (.22, 2.25, .03)), g, where=lambda q: (q[:, 1] > .5) & (q[:, 2] > 1.0))
        K.groove(BACK, outline((-.63, 1.4, 0), (.63, 1.4, 0), (.615, .690, .03), (-.615, .690, .03)), g, on=(*skin, BLACK), where=lambda q: (q[:, 2] < -1.95) & (q[:, 1] < 1.2) & (q[:, 1] > .6), face=.05)
        for x, y in ((529, 224), (750, 205)): # handles in their cups
            if hi: hollow(c, K, SIDE, S.side((x, y + 9, .02), (x + 11, y + 2, .02), (x + 49, y, .02), (x + 50, y + 8, .02), (x + 41, y + 15, .02), (x + 3, y + 16, .02)), (-.022, 0, 0), PAINT, PAINT, on=skin)
            q, n = K.trace(SIDE, [((S.mid - x - a) * S.k, (S.g - y - b) * S.k) for a, b in ((1, 10.5), (12, 7), (30, 5.5), (48, 4.5))], .010); c.tube(q, [.010, .015, .015, .010], PAINT, n=8, flat=.8, mirror=True, up=n)
        hollow(c, K, SIDE, S.side((308, 227, .008), (353, 205, .008), (327, 240, .008)), (-.045, 0, -.02), PLASTIC, HONEY, on=skin); bar(c, K, SIDE, ((S.mid - 312) * S.k, (S.g - 227) * S.k), ((S.mid - 340) * S.k, (S.g - 218) * S.k), .005, BLACK, 4, -.006)
    K.part[(K.norms()[:, 1] < -.7) & (K.mids()[:, 1] < .36) & np.isin(K.part, (*skin, PLASTIC))] = UNDER
    n0 = len(c.M); wells(c, K, body)
    for k in range(n0, len(c.M)): c.M[k] = np.where(c.M[k] == PAINT, PLASTIC, c.M[k]) # the rolled edge belongs to the cladding
    # blades: chin, sills, roof; aerial
    u = np.linspace(0, 1, (14, 7, 4)[lod]); X = .87 * u; Z = np.array([float(body.nose(.27)) - float(body.sweepF(x)) for x in X])
    c.loft([[(x, .252, s - .10), (x, .246, s + .022), (x, .232, s + .024), (x, .224, s - .10)] for x, s in zip(X, Z)], PLASTIC, mirror=True)
    a = np.linspace(.93, -.90, (12, 6, 3)[lod]); w = body.wide(a) - .035; o = .030 * ss(1, .7, np.abs(a - .015) / .915); c.loft([[(x - .03, .30, s), (x + q, .268, s), (x + q, .250, s), (x - .05, .215, s)] for x, q, s in zip(w, o, a)], PLASTIC, mirror=True)
    x = np.array((0, .06, .14, .34, .48, .535, .555)); y = np.array((1.462, 1.462, 1.460, 1.450, 1.436, 1.418, 1.385)); e = np.array((1.700, 1.715, 1.735, 1.745, 1.735, 1.715, 1.68)); c.loft([[(a, b - .010, -1.44), (a, b + .004, -1.50), (a, b - .012, -q), (a, b - .024, -q + .004), (a, b - .045, -1.56)] for a, b, q in zip(x, y, e)], PAINT, mirror=True)
    if lod < 2: r_ = lambda s: float(body.roof(s)); c.loft([[(math.sin(t) * w * k, h, m + math.cos(t) * l * k) for t in np.arange(10) * math.pi / 5] for k, h, w, l, m in ((1, r_(-1.31) - .02, .034, .11, -1.31), (.9, r_(-1.31) + .012, .024, .105, -1.32), (.62, r_(-1.31) + .040, .013, .09, -1.355), (.35, r_(-1.31) + .060, .007, .075, -1.385))], BLACK)
    if lod < 2: lining(c, K, 1.10)
    inside(c, C, T, K, body)
    mirror_(c)
    if hi: trim_(c); overhead(c, body, .235); collars(c, K)
    if lod < 2:
        for w in (1, -1): q, n = K.trace(FRONT, [(w * .02 if w > 0 else -.62, 1.158), (w * .32 if w > 0 else -.32, 1.168), (w * .62 if w > 0 else -.02, 1.185)], .012); c.tube(q, .007, WIPER, n=5)
        b, n = K.ray(FRONT, 0, .800); badge(c, b, n, (0, 1, 0), crest(1.1)); b, n = K.ray(BACK, 0, 1.055); badge(c, b, n, (0, 1, 0), crest(1.7)); K.area(BACK, outline((-.21, 1.462, 0), (.21, 1.462, 0), (.21, 1.468, 0), (-.21, 1.468, 0)), BRAKE, on=(BLACK,), face=.02) if hi else None
    done(c, K, ((.0009, .28, .14), (.0032, .4, .30), (.010, .8, .5))[lod]); return c
NAME = 'raijin'
DARK = (.075, .075, .08), (.045, .045, .048)
def rim(lod, rear=False): # five stems that fork before they reach the rim
    w = .285 if not rear else .315; c = wheel(lod, R, .300, w, 0, cap=crest(.75), col=(.05, .05, .053), disc=.20); X = w / 2 - .022
    for i in range(5):
        a = i * .4 * math.pi; spoke(c, X, [(.045, a, .040, -.020), (.105, a, .044, -.012), (.168, a, .054, -.004)], DARK)
        for k in (-1, 1): spoke(c, X, [(.150, a + k * .055, .026, -.006), (.205, a + k * .17, .025, -.001), (.262, a + k * .285, .024, .001), (.293, a + k * .29, .030, .002)], DARK)
    return c
def brake(rear=False): return caliper(0, .20, colour)
