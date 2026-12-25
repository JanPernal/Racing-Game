# The brick quarter: brown brick terraces, semi-detached houses and cottages in the British manner. Taken off the map because they do not belong in Japan, and kept for a place where they do.
# BLENDER=... tools/world/build.sh brick writes assets/shelf/brick.nsm and .txt. The game does not load that folder; to use the houses again, move both files to assets/packs and choose them in places.cpp by the tag br.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
_o, kit.ONLY, kit.done = kit.ONLY, ['-'], lambda: None # walls, windows and roofs are the parts of homes.py; its own models are not built here
import homes
from homes import *
kit.ONLY = homes.ONLY = ONLY = _o
BK, BK2, BK3, GREEN, BLACK, SLATE, SLATE2, POT = (.255, .158, .115), (.225, .136, .102), (.285, .182, .132), (.016, .042, .029), (.018, .019, .021), (.120, .128, .145), (.098, .103, .116), (.46, .20, .11)
def chimney(m, x, z, y0, y1, o, w=.95, d=.50, pots=2):
    B = ('SIDING', o.bk, 5); m.w = 2; m.bx(x - w / 2, x + w / 2, y0, y1, z - d / 2, z + d / 2, *B, 'd')
    if m.lod < 2:
        [m.bx(x - w / 2 - e, x + w / 2 + e, q0, q1, z - d / 2 - e, z + d / 2 + e, 'SIDING', c, k) for e, q0, q1, c, k in ((.04, y1 - .38, y1 - .30, o.bk, 5), (.07, y1 - .16, y1, STONEC, 6))]
        for k in range(pots): q = x + (k + .5 - pots / 2) * w / pots; m.cyl((q, y1, z), (q, y1 + .42, z), .12, .10, 8 if m.lod == 0 else 5, 'SIDING', POT, 6); m.lod == 0 and m.cyl((q, y1 + .36, z), (q, y1 + .45, z), .125, .125, 8, 'SIDING', POT, 6)
        m.lod == 0 and m.bx(x - w / 2 - .03, x + w / 2 + .03, y0 - .1, y0 + .55, z - d / 2 - .03, z + d / 2 + .03, 'METAL', LEAD, 0, 'du') if o.lead else None
    m.w = 1
def bay(m, x, w, d, y0, y1, o, z=0, roof=True, floors=((.95, 1.55),)): # canted bay window: white panels, sashes, slate hood or a leaded top
    p = [(x - w / 2, z), (x - w / 2 + d * .85, z + d), (x + w / 2 - d * .85, z + d), (x + w / 2, z)]; col = SASH
    for i in range(3):
        f = Pl(m, p[i], p[i + 1]); n = 2 if i == 1 and f.L > 1.3 else 1; q = f.L / n; f.wall(0, f.L, (-2.5 if m.lod == 2 else -.5) if y0 < 1 else y0, y1, 'SIDING', col, 6, [((k + .5) * q, y0 + s, q - .16, h, 'w') for s, h in floors for k in range(n)], None, .06)
        if m.lod == 0:
            for g0, g1 in zip([.16] + [s + h + .20 for s, h in floors], [s - .14 for s, h in floors]): [f.box(k * q + .14, (k + 1) * q - .14, y0 + g0, y0 + g1, 0, .025, 'SIDING', tuple(c * .90 for c in col), 6) for k in range(n)]
            f.box(-.03, f.L + .03, y0 - .02, y0 + .08, 0, .05, 'SIDING', STONEC, 6)
    if m.lod < 2: # cornice, black gutter line, hood
        def ring(e, y): return [(x - w / 2 - e, y, z), (x - w / 2 + d * .85 - e * .5, y, z + d + e), (x + w / 2 - d * .85 + e * .5, y, z + d + e), (x + w / 2 + e, y, z)]
        A0, B0, C0 = ring(.02, y1 - .16), ring(.14, y1), ring(.14, y1 + .08)
        for i in range(3): m.poly([A0[i], A0[i + 1], B0[i + 1], B0[i]], 'SIDING', col, 6); m.poly([B0[i], B0[i + 1], C0[i + 1], C0[i]], 'METAL', BLACK)
    if roof:
        i = len(m.f); r = .62; e = .14; b = [(x - w / 2 - e, y1 + .08, z), (x - w / 2 + d * .85 - .07, y1 + .08, z + d + e), (x + w / 2 - d * .85 + .07, y1 + .08, z + d + e), (x + w / 2 + e, y1 + .08, z)]; t = [(x - w / 2 + d * .9, y1 + r, z), (x + w / 2 - d * .9, y1 + r, z)]; g = hypot(r, d + e); m.w = 3
        m.poly([b[1], b[2], t[1], t[0]], 'KAWARA', o.sl, 0, [(b[1][0], 0), (b[2][0], 0), (t[1][0], g), (t[0][0], g)]); m.poly([b[0], b[1], t[0]], 'KAWARA', o.sl, 0, [(0, 0), (1, 0), (.8, g)]); m.poly([b[2], b[3], t[1]], 'KAWARA', o.sl, 0, [(0, 0), (1, 0), (.2, g)]); shingle(m, i); m.w = 1
        if m.lod == 0: [m.cyl(p, q, .035, .035, 5, 'METAL', LEAD) for p, q in ((b[1], t[0]), (b[2], t[1]), (t[0], t[1]))]
    else: m.poly([(p[k][0], y1 + .08, p[k][1]) for k in range(4)], 'METAL', LEAD)
def porch(m, a, y, h, o, z=0): # around the front door at x = a: pil white pilasters with an entablature, gab gabled hood on brackets, box open porch on posts, arch stone surround
    f = W(m, 'f', z); w = .56; k = o.porch; c = SASH
    if m.lod < 2:
        n = max(1, round(y / .17)); D = .34; [m.bx(a - .75, a + .75, -.6 if i == 0 else y * i / n - .02, y * (i + 1) / n, z, z + D * (n - i) + .12, 'STONE', (.95, .90, .82), 1, 'db') for i in range(n)]
        if k == 'pil': [f.box(a + s * (w + .16) - .13, a + s * (w + .16) + .13, y, y + h + .04, 0, .12, 'SIDING', c, 6, 'bd') for s in (-1, 1)]; f.box(a - w - .36, a + w + .36, y + h + .04, y + h + .30, 0, .16, 'SIDING', c, 6); f.box(a - w - .45, a + w + .45, y + h + .30, y + h + .38, 0, .30, 'SIDING', c, 6)
        if k == 'arch': [f.box(a + s * (w + .11) - .11, a + s * (w + .11) + .11, y, y + h, 0, .06, 'SIDING', STONEC, 6, 'bd') for s in (-1, 1)]; f.box(a - w - .22, a + w + .22, y + h, y + h + .26, 0, .07, 'SIDING', STONEC, 6); f.box(a - .12, a + .12, y + h - .03, y + h + .33, .07, .11, 'SIDING', STONEC, 6)
        if k == 'box': [(m.bx(a + s * .72 - .06, a + s * .72 + .06, y, y + h + .06, z + .78, z + .90, 'WOOD', c, 0, 'd'), f.box(a + s * .72 - .06, a + s * .72 + .06, y, y + h + .06, 0, .06, 'WOOD', c, 0, 'bd')) for s in (-1, 1)]
    if k in ('gab', 'box'):
        d = .75 if k == 'gab' else 1.0; y2 = y + h + .06; sroof(m, a - .74, a + .74, z - .05, z + d, y2 + .14, .52, .14, col=o.sl, axis='z', infill=('SIDING', c, 6), og=.10, wood=c, soffit=c, gutter=False)
        if m.lod < 2: [m.bx(a + s * .68 - .06, a + s * .68 + .06, y2 - .02, y2 + .14, z, z + d, 'WOOD', c, 0, 'b') for s in (-1, 1)]; m.bx(a - .74, a + .74, y2 - .02, y2 + .14, z + d - .10, z + d, 'WOOD', c); k == 'gab' and [m.tube([(a + s * .68, y2 - .75, z + .02), (a + s * .68, y2 - .40, z + .18), (a + s * .68, y2 - .04, z + d - .12)], .045, 5, 'WOOD', c) for s in (-1, 1)]
    ly = y + h - .30; s = 1 if a < 0 else -1; lx = a + s * .98
    if m.lod < 2 and k != 'pil' or m.lod == 0: m.bx(lx - .09, lx + .09, ly - .16, ly + .16, z + .06, z + .24, 'EMISSIVE', (1, .72, .42), 12); m.bx(lx - .11, lx + .11, ly + .16, ly + .21, z, z + .26, 'METAL', BLACK)
    m.lights.append((lx, ly, z + .42, 9, 5.6, 2.8, 8, .12))
def dormer(m, x, z, y, w, o, D=2.2): # white dormer window with its own small slate roof; (x, z) middle of its front, y sill height
    walls(m, x - w / 2, x + w / 2, z - D, z, y - .6, y + 1.25, ('SIDING', SASH, 6), 'flr', f=[(x, y + .05, w - .30, 1.05, 'w')], rec=.05); sroof(m, x - w / 2, x + w / 2, z - D, z, y + 1.25, .55, .14, col=o.sl, axis='z', infill=('SIDING', SASH, 6), og=.12, wood=SASH, soffit=SASH, gutter=False)
def dentil(m, x0, x1, y, z, o): # brick teeth under the eaves
    if m.lod < 2: f = W(m, 'f', z); f.box(x0, x1, y - .10, y, 0, .07, 'SIDING', STONEC, 6); m.lod == 0 and [f.box(q - .055, q + .055, y - .21, y - .10, 0, .06, 'SIDING', STONEC, 6) for q in lin(x0 + .12, x1 - .12, round((x1 - x0) / .30))]
def ivy(m, x0, x1, y1, seed, z=0): # climber on the wall around a corner of the facade
    if m.lod == 2: return
    r = random.Random(seed); n = 150 if m.lod == 0 else 34; g = 1 if m.lod == 0 else 1.9
    for k in range(n): t = r.random(); y = y1 * t ** .8 + .1; w = (1 - t * .62) * (x1 - x0); x = x0 + r.random() * w if x0 < 0 else x1 - r.random() * w; s = r.uniform(.12, .20) * g; a = r.uniform(-.8, .8); c = r.uniform(.7, 1.15); u, v = V(cos(a), sin(a), r.uniform(.1, .4)) * s, V(-sin(a), cos(a), r.uniform(-.3, .2)) * s; q = V(x, y, z + r.uniform(.05, .14)); m.poly([q - u - v * .5, q + u * .8 - v * .7, q + u * .6 + v, q - u * .7 + v * .8], 'LEAF', (.20 * c, .27 * c, .13 * c))
BRK = dict(bk=BK, sl=SLATE, door=GREEN, base=.51, up=2.85, pitch=.72, porch='pil', lead=1, bay=1, dorm=0, ivy=0)
def terr(m, o, end): # house in a row: party walls flush at +-hx, each carries half of the raised fire wall, so neighbours of any height join; end: the right side is free
    L = m.lod; X, D = o.W / 2, o.D; B = ('SIDING', o.bk, 5); m.door = o.door; m.seed = o.seed; y1 = o.base + 2.95; y2 = y1 + o.up; s = o.ds; dx = s * (X - 1.05); bx_ = -s * (X - 1.72); wu = 1.05
    up = [(bx_, y1 + .75, 1.5 if o.bay < 2 else .1, 1.65, 'W2' if o.bay < 2 else 'N'), (dx, y1 + .75, wu, 1.65, 'W')]
    walls(m, -X, X, -D, 0, 0 if L else -2.5, y2, B, 'fblr', f=[(dx, o.base, 1.06, 2.55, 'D')] + ([] if o.bay else [(bx_, o.base + .75, 1.6, 1.75, 'W2')]) + [q for q in up if q[4] != 'N'], b=[(-s * 1.3, .5 + .75, 1.5, 1.5, 'W2'), (s * 1.5, .3, .95, 2.1, 'D'), (-1.3, y1 + .75, 1.1, 1.5, 'W'), (1.4, y1 + .75, 1.1, 1.5, 'W')], r=[(2.0, y1 + .75, .95, 1.6, 'W'), (D - 2.2, y1 + .75, .95, 1.6, 'W'), (D - 2.4, o.base + .8, 1.05, 1.6, 'W')] if end else [])
    if L < 2: m.bx(-X, X, -2.5, .02, -D, 0, 'CONCRETE', (.40, .39, .37), 0, 'ud'); f = W(m, 'f', 0); f.box(-X, X, -.4, .34, 0, .05, 'SIDING', STONEC, 6, 'bdlr'); f.box(-X, X, y1 + .30, y1 + .44, 0, .05, 'SIDING', STONEC, 6, 'blr')
    R = D / 2 * o.pitch; ov = .24; i = len(m.f); S.roof(m, -X, X, -D, 0, y2, R, ov, kind='slate', col=o.sl, infill=('SIDING', o.bk, 5), og=0, wood=SASH, soffit=SASH, gutter=False); shingle(m, i); dentil(m, -X, X, y2 - .12, 0, o)
    P_ = [(ov - .06, y2 - (ov - .06) * o.pitch), (-D / 2, y2 + R), (-D - ov + .06, y2 - (ov - .06) * o.pitch)]
    for x0, x1 in ((-X, -X + .17), (X - .17, X)): rake(m, x0, x1, P_, -.30, .30, *B); L < 2 and rake(m, x0, x1, P_, .30, .38, 'SIDING', STONEC, 6)
    if o.bay: bay(m, bx_, 2.5, .72, o.base, y1 - .02 if o.bay < 2 else y2 - .35, o, floors=((.78, 1.70),) if o.bay < 2 else ((.78, 1.65), (3.62, 1.65)), roof=o.bay < 2 or o.pitch < .7)
    porch(m, dx, o.base, 2.6, o); cx = X - .60; [chimney(m, q, -D / 2 - .1, y2 + R - .5, y2 + R + 1.15, o, .94, .56, 3) for q in ([cx, -cx] if o.k == 2 else [cx])]
    if o.dorm: dormer(m, bx_ if o.dorm == 1 else 0, -1.25, y2 + 1.05, 1.35 if o.dorm == 1 else 2.0, o)
    gutter(m, -X + .18, X - .18, y2 - ov * o.pitch - .02, ov + .05, 0, .2, s * (X - .30)); o.ivy and ivy(m, *((-X + .22, -X + 1.2) if s > 0 else (X - 1.2, X - .22)), 4.8, o.seed); centred(m, -X, X, D); m.boxes = [(0, -D / 2, X, D / 2, -2.5, y2 + 1.2)]
def var_t(W0): return (dict(), dict(ds=-1, bay=2, bk=BK2, door=BLACK, porch='arch', up=2.95), dict(porch='gab', dorm=1, bay=0, bk=BK3, ivy=1, sl=SLATE2), dict(ds=-1, porch='box', bay=1, base=.68, door=BLACK), dict(bay=0, porch='pil', dorm=2, pitch=.80, bk=BK2, door=BLACK), dict(bay=2, porch='gab', ds=-1, up=2.7, pitch=.64, bk=BK3, sl=SLATE2))
T0 = dict(BRK, W=5.8, D=9.0, ds=1)
for q, (nm, mir) in enumerate((('hobr1', 0),)): # letters a c e: free side on the right, b d f mirrored, so on the left
    for k, v in enumerate(var_t(0)): u = {**dict(seed=k * 5 + 2, k=k), **T0, **v, 'mir': k & 1}; u['ds'] *= -1 if k & 1 else 1; put(nm + 'abcdef'[k], lambda m, o: terr(m, o, 1), 'low', 'br,terrace,end,' + ('left' if k & 1 else 'right'), SimpleNamespace(**u), (4600 if k < 3 else 2600, 850, 60))
family('hobr2', lambda m, o: terr(m, o, 0), 'low', 'br,terrace,mid,small', T0, *[{**v, 'seed': 40 + 7 * k, 'k': k + 2} for k, v in enumerate(var_t(0))])
def pair(m, o): # semi-detached: two mirrored halves under one hipped roof, a wing with a white barge board on each half
    X, D = o.W / 2, o.D; B = ('SIDING', o.bk, 5); y1 = o.base + 2.9; y2 = y1 + o.up; ww, wd = o.wing, .9; z = -wd
    def half(m, seed): # x from 0 to X
        L = m.lod; m.door = o.door; m.seed = seed; m.lights = []; w0, w1 = (X - ww, X) if o.out else (0, ww); a = (w0 + w1) / 2; dx = 1.0 if o.out else X - 1.05; ux = (X - ww) / 2 if o.out else (ww + X) / 2; y0 = 0 if L else -2.5
        walls(m, 0, X, -D, z, y0, y2, B, 'fbr', f=[(dx, o.base, 1.06, 2.5, 'D'), (ux, y1 + .75, 1.1, 1.55, 'W')], b=[(1.5, 1.2, 1.4, 1.5, 'W2'), (4.2, .3, .95, 2.1, 'D'), (1.6, y1 + .75, 1.1, 1.5, 'W'), (4.3, y1 + .75, 1.1, 1.5, 'W')], r=[(2.6, y1 + .75, .95, 1.55, 'W'), (D - wd - 2.2, y1 + .75, .95, 1.55, 'W'), (D - wd - 2.6, o.base + .8, 1.05, 1.6, 'W')])
        walls(m, w0, w1, z, 0, y0, y2, B, 'flr', f=[(a, y1 + .75, 1.7, 1.6, 'W2')] + ([] if o.bay else [(a, o.base + .75, 1.7, 1.7, 'W2')])); g = ww / 2 * .95
        S.roof(m, w0, w1, -D / 2, 0, y2, g, .32, kind='slate', col=o.sl, axis='z', infill=('SIDING', SASH, 6) if o.tim else B, og=.30, wood=SASH, soffit=SASH, gutter=False)
        if L < 2:
            f = W(m, 'f', 0); m.bx(0, X + .04, -2.5, .34, -D, z + .04, 'SIDING', STONEC, 6, 'dl'); m.bx(w0 - .04, w1 + .04, -2.5, .34, z, .04, 'SIDING', STONEC, 6, 'db'); f.box(w0, w1, y1 + .30, y1 + .44, 0, .05, 'SIDING', STONEC, 6)
            if o.tim: f.box(w0, w1, y2 - .08, y2 + .10, 0, .08, 'WOOD', BLACK); [f.box(a + q - .06, a + q + .06, y2 + .10, y2 + g * (1 - abs(q) / (ww / 2)) - .16, 0, .05, 'WOOD', BLACK, 0, 'bd') for q in (-1.05, -.52, 0, .52, 1.05)]
            else: f.box(a - .28, a + .28, y2 + .45, y2 + 1.0, 0, .04, 'SIDING', STONEC, 6)
            m.cyl((a, y2 + g - .1, .26), (a, y2 + g + .55, .26), .05, .025, 6, 'WOOD', SASH); dentil(m, *((0, X - ww) if o.out else (ww, X)), y2 - .05, z, o)
        if o.bay: bay(m, a, 2.5, .72, o.base, y1 - .02, o)
        porch(m, dx, o.base, 2.55, o, z); gutter(m, *((0, X - ww - .32) if o.out else (ww + .32, X + .3)), y2 - .32 * o.pitch, z + .37, z, .2, .22 if o.out else X - .16); chimney(m, X - 1.9, -D * .62, y2 + 1.2, y2 + D / 2 * o.pitch + .9, o, .9, .5, 2)
    q = [G(m.lod), G(m.lod)]; half(q[0], o.seed); half(q[1], o.seed + 3); flip(q[1]); i = len(m.f); [m.add(k) for k in q]; m.lights = q[0].lights + q[1].lights
    S.roof(m, -X, X, -D, z, y2, (D - wd) / 2 * o.pitch, .32, kind='slate', col=o.sl, form=o.form, infill=B, og=.12, wood=SASH, soffit=SASH, gutter=False); shingle(m, i); chimney(m, 0, -D / 2 - .4, y2 + (D - wd) / 2 * o.pitch - .6, y2 + (D - wd) / 2 * o.pitch + 1.1, o, 1.5, .6, 4)
    centred(m, -X, X, D); m.boxes = [(0, (z - D) / 2, X, (D - wd) / 2, -2.5, y2 + 1), *[(s * ((X - ww / 2) if o.out else ww / 2), z / 2, ww / 2, wd / 2, -2.5, y2 + 1) for s in (-1, 1)]]
family('hobr3', pair, 'low', 'br,semi,large', dict(BRK, W=12.4, D=9.4, wing=3.3, out=1, form='hip', tim=0, pitch=.70, up=2.75, porch='gab'),
    dict(), dict(out=0, bk=BK2, door=BLACK, porch='box', tim=1, wing=3.1), dict(form='gable', bay=0, bk=BK3, sl=SLATE2, porch='arch'), dict(tim=1, bk=BK3, door=BLACK, porch='pil', pitch=.62, W=11.8), dict(out=0, bay=0, form='gable', porch='gab', base=.68, sl=SLATE2, bk=BK2), lo=3500)

def cottage(m, o): # small detached house: gabled wing with a bay window, porch in the corner, hipped or gabled main roof; annex: garage or garden room
    a_ = o.ann; X0, W_, D = -(o.W + a_) / 2, o.W, o.D; X1 = X0 + W_; B = ('SIDING', o.bk, 5); m.door = o.door; m.seed = o.seed; L = m.lod; y0 = 0 if L else -2.5; y1 = o.base + 2.85; y2 = y1 + o.up; ww, wd = o.wing, o.wd; z = -wd; c = X0 + ww / 2; dx = X0 + ww + (.95 if o.porch != 'pil' else (W_ - ww) / 2); one = o.up < 2
    ux = X0 + (ww + W_) / 2 + .2
    walls(m, X0, X1, -D, z, y0, y2, B, 'fblr', f=[(dx, o.base, 1.06, 2.45, 'D')] + ([] if one else [(ux, y1 + .7, 1.5, 1.5, 'W2')]) + ([(X1 - .85, o.base + .85, .9, 1.55, 'W')] if W_ - ww > 3.6 else []), b=[(X0 + 1.7, 1.2, 1.5, 1.5, 'W2'), (X1 - 1.7, .3, .95, 2.1, 'D')] + ([] if one else [(X0 + 1.7, y1 + .7, 1.1, 1.45, 'W'), (X1 - 1.7, y1 + .7, 1.1, 1.45, 'W')]), r=([] if a_ else [(2.2, o.base + .8, 1.05, 1.6, 'W')]) + ([] if one else [(2.0, y1 + .7, 1.0, 1.45, 'W'), (D - wd - 2, y1 + .7, 1.0, 1.45, 'W')]), l=[(D - wd - 2.0, o.base + .8, 1.05, 1.6, 'W')] + ([] if one else [(2.4, y1 + .7, 1.0, 1.45, 'W')]))
    g = ww / 2 * .98; walls(m, X0, X0 + ww, z, 0, y0, y2, B, 'flr', f=([] if one else [(c, y1 + .7, 1.7, 1.5, 'W2')]) + ([] if o.bay else [(c, o.base + .75, 1.7, 1.7, 'W2')])); i = len(m.f)
    S.roof(m, X0, X0 + ww, -D / 2, 0, y2, g, .32, kind='slate', col=o.sl, axis='z', infill=('SIDING', SASH, 6) if o.tim else B, og=.30, wood=SASH, soffit=SASH, gutter=False); R = (D - wd) / 2 * o.pitch; S.roof(m, X0, X1, -D, z, y2, R, .32, kind='slate', col=o.sl, form=o.form, infill=B, og=.22, wood=SASH, soffit=SASH, gutter=False); shingle(m, i); f = W(m, 'f', 0)
    if L < 2:
        m.bx(X0 - .04, X1 + .04, -2.5, .34, -D - .04, z + .04, 'SIDING', STONEC, 6, 'd'); m.bx(X0 - .04, X0 + ww + .04, -2.5, .34, z, .04, 'SIDING', STONEC, 6, 'db'); one or f.box(X0, X0 + ww, y1 + .28, y1 + .42, 0, .05, 'SIDING', STONEC, 6); m.cyl((c, y2 + g - .1, .26), (c, y2 + g + .55, .26), .05, .025, 6, 'WOOD', SASH); dentil(m, X0 + ww, X1, y2 - .05, z, o)
        if o.tim: f.box(X0, X0 + ww, y2 - .08, y2 + .10, 0, .08, 'WOOD', BLACK); [f.box(c + q - .06, c + q + .06, y2 + .10, y2 + g * (1 - abs(q) / (ww / 2)) - .16, 0, .05, 'WOOD', BLACK, 0, 'bd') for q in (-1.05, -.52, 0, .52, 1.05)]
        else: walls(m, c - .3, c + .3, -.3, .02, y2 + .5, y2 + 1.15, ('SIDING', STONEC, 6), 'f')
    if o.bay: bay(m, c, 2.5, .72, o.base, y1 - .02 if not one else y2 - .12, o)
    porch(m, dx, o.base, 2.5, o, z); gutter(m, X0 + ww + .32, X1 + .2, y2 - .32 * o.pitch, z + .37, z, .2, X1 - .16); chimney(m, X1 - .9 if o.form == 'gable' else X1 - 2.6, -D / 2 - 1.2, y2 + .8, y2 + R + 1.0, o, .95, .55, 2)
    if o.dorm: dormer(m, X1 - 1.9, z - .75, y2 + .75, 1.35, o)
    if a_: h = 2.75; walls(m, X1, X1 + a_, -D + 1.5, z - .9, y0, h, B, 'fbr', f=[(X1 + a_ / 2, .06, a_ - .7, 2.15, 'G')] if o.gar else [(X1 + a_ / 2, o.base + .6, a_ - 1.1, 1.6, 'W2')], r=[(2.0, 1.2, 1.1, 1.3, 'W')]); i = len(m.f); S.roof(m, X1 + .02, X1 + a_, -D + 1.5, z - .9, h, a_ / 2 * .8, .25, kind='slate', col=o.sl, axis='z', infill=B, og=.15, wood=SASH, soffit=SASH, gutter=False); shingle(m, i); L < 2 and m.bx(X1, X1 + a_ + .04, -2.5, .05, -D + 1.46, z - .86, 'CONCRETE', (.4, .39, .37), 0, 'dl')
    o.ivy and ivy(m, X1 - 3.4, X1 - 2.2, y2 - .6, o.seed, z); centred(m, X0, X1 + a_, D); m.boxes = [((X0 + X1) / 2, (z - D) / 2, W_ / 2, (D - wd) / 2, -2.5, y2 + 1), (c, z / 2, ww / 2, wd / 2, -2.5, y2 + 1)] + ([(X1 + a_ / 2, (z - .9 - D + 1.5) / 2, a_ / 2, (D - wd - 2.4) / 2, -2.5, 3.4)] if a_ else [])
family('hobr4', cottage, 'low', 'br,detached', dict(BRK, W=7.8, D=8.6, wing=3.4, wd=1.0, form='gable', tim=0, up=2.7, porch='gab', ann=0, gar=0, base=.34, tag=',small'),
    dict(), dict(mir=1, ann=3.2, gar=1, bk=BK2, door=BLACK, porch='arch', form='hip', tag=''), dict(up=.55, W=9.0, dorm=1, bk=BK3, porch='box', pitch=.85, ivy=1), dict(mir=1, tim=1, bay=0, sl=SLATE2, bk=BK3, door=BLACK, porch='gab', form='hip', wing=3.2), dict(up=.6, W=8.6, dorm=1, pitch=.92, ann=2.9, gar=0, bk=BK2, porch='gab', tim=1, tag=''))

# ------------------------------------------------------------ garden walls
LIME = ('SIDING', STONEC, 6)
def brun(m, a0, a1): m.bx(a0, a1, -.6, .16, -.15, .15, 'SIDING', tuple(c * .86 for c in BK), 5, 'd'); m.bx(a0, a1, .16, .92, -.11, .11, 'SIDING', BK, 5, 'ud'); m.bx(a0, a1, .92, .99, -.16, .16, *LIME)
def brwall(m, l): brun(m, -1, 1)
def brpillar(m, l): pillar(m, 0, 0, .20, 1.22, 'SIDING', BK2, 5, LIME)
def brgate(m, l): # iron garden gate between two pillars
    [pillar(m, s * .80, 0, .20, 1.22, 'SIDING', BK2, 5, LIME) for s in (-1, 1)]; [m.bx(-.57, .57, y, y + .035, -.018, .018, 'METAL', IRONG) for y in (.14, .84)]; n = 9 if l == 0 else 5
    for k in range(n): x = -.555 + 1.11 * k / (n - 1); t = 1.0 + .12 * sin(pi * k / (n - 1)); m.cyl((x, .08, 0), (x, t, 0), .011, .011, 5 if l == 0 else 3, 'METAL', IRONG); l == 0 and m.cyl((x, t, 0), (x, t + .07, 0), .020, .002, 5, 'METAL', IRONG)
    l == 0 and (m.box((.50, .72, .03), (.05, .07, .02), 'METAL', IRONG), [m.box((-.585, y, 0), (.03, .02, .02), 'METAL', IRONG) for y in (.25, .80)])
part('brwall', brwall, 'br,wall,run2', 1, .16); part('brpillar', brpillar, 'br,pillar', .25, .25); part('brgate', brgate, 'br,gate,run2', 1.05, .25, [(-.8, 0, .2, .2, -.5, 1.3), (.8, 0, .2, .2, -.5, 1.3), (0, 0, .6, .05, 0, 1.1)])
part('brletter', lambda m, l: letter(m, l, (.020, .045, .032), .86), 'br,letter', .2, .25, breaks=5)
OUT_ = os.path.join(kit.ROOT, 'build/try' if ONLY else 'assets/shelf'); os.makedirs(OUT_, exist_ok=True); A.write(os.path.join(OUT_, 'brick.nsm')); open(os.path.join(OUT_, 'brick.txt'), 'w').write('\n'.join(kit.TEXT) + '\n')
