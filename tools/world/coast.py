# Sea villages: tiled fishing houses, Okinawan houses, boat houses, villas, beach and harbour buildings, boats and quay furniture. Names start with "co".
# Houses stand with y = 0 on the ground; models with the tag `water` have y = 0 at the water level and reach down to y = -4 ... -7.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
PI = math.pi; BLACK, BLUE, RED, SEA, GREY = (.10, .105, .115), (.17, .205, .255), (.34, .155, .10), (.15, .255, .335), (.23, .24, .25)  # roof tiles
OLD, TAR, BROWN, PALE, SLAT = (.36, .325, .285), (.115, .095, .08), (.30, .20, .135), (.52, .43, .33), (.22, .145, .095)  # timber: weathered, charred, oiled, new, lattice
CON, DARK, STEEL, WHITE, ALU, BRONZE, TEAK = (.50, .49, .46), (.055, .055, .06), (.60, .60, .58), (.86, .86, .83), (.62, .61, .58), (.13, .11, .095), (.40, .27, .17)
WARM, COOL, LAMPC = (1, .72, .40), (.88, .96, 1), (14, 8, 3.5)
FLOAT = [(.55, .15, .06), (.62, .33, .09), (.66, .64, .58), (.12, .22, .33), (.60, .50, .17)]
CLOTH = [(.80, .80, .77), (.42, .55, .72), (.74, .46, .42), (.80, .72, .48), (.30, .34, .40), (.45, .60, .52)]

# strokes of the few characters painted on signs, curtains and hulls, in a square of 10 x 10
G = {'氷': '5,9.5 5,1 3.9,1.8;1,6.5 3.7,6.5 1,2;8.8,7.6 6,5.6;5.3,6.2 9.2,1.4;2.7,9.2 3.9,8', 'ゆ': '2,8.5 1.7,5 2.2,2.6 3,5.4 5,7.4 7.4,7 8.5,5 7.4,3 5.6,2.7;5.6,9.6 5.9,5 5.3,2 3.8,.5',
     '魚': '3.5,9.6 1.4,7;3.5,8.8 6.6,8.8 5.6,7.2;2.4,7.2 7.6,7.2 7.6,3.4 2.4,3.4 2.4,7.2;2.4,5.3 7.6,5.3;5,7.2 5,3.4;2,2.3 1.1,.6;4,2.3 3.7,.8;6,2.3 6.3,.8;8,2.3 9,.6', '海': '1.4,9 2.4,8.1;.7,6.5 1.8,5.7;.9,.9 2.6,3.8;4.7,9.7 3.4,7;4.2,8.4 9.2,8.4;4.4,6.8 3.8,2.2 8.1,2.2 8.6,6.8 4.4,6.8;3,4.5 9.6,4.5;6.3,6.8 6,2.2;8.1,2.2 7.4,.7',
     '民': '2,9 8,9 8,6.6 2,6.6;2,9 2,1 4.6,2;2,4.4 8.9,4.4;4.8,6.6 6,3 8.5,.8 9.3,2.5', '宿': '5,9.9 5,8.8;1,7.4 1,8.8 9,8.8 9,7.4;3.2,7.8 1.3,4.8;2.4,6.3 2.4,.7;4,7 9.2,7;6.5,7 5.8,5.3;4.6,5.2 8.6,5.2 8.6,.9 4.6,.9 4.6,5.2;4.6,3.1 8.6,3.1',
     '食': '5,9.8 .9,6.2;5,9.8 9.1,6.2;3.4,7.4 6.7,7.4;3,6 7.2,6 7.2,3.5 3,3.5;3,4.8 7.2,4.8;3,6 3,1 5,1.8;4.8,3.5 9.1,.7;8.2,3 6.6,2.2', '堂': '5,9.8 5,8;2.5,9.5 3.4,8.2;7.5,9.5 6.6,8.2;1.1,6.4 1.1,7.8 8.9,7.8 8.9,6.4;3.2,6.4 6.8,6.4 6.8,4.6 3.2,4.6 3.2,6.4;2,2.8 8,2.8;5,4.6 5,.9;1,.9 9,.9',
     '市': '5,9.8 5,8.2;.9,8.2 9.1,8.2;2.2,2 2.2,6 7.8,6 7.8,2.3;5,8.2 5,.3', '場': '.5,6.5 3.6,6.5;2,9.2 2,2.2;.4,1.6 3.7,2.9;5,9.4 8.6,9.4 8.6,6 5,6 5,9.4;5,7.7 8.6,7.7;4,4.8 9.6,4.8;5.5,4.8 3.8,2.4;5,3.5 9,3.5 8.2,.6;6.7,3.5 5,.8',
     '丸': '1.4,6.8 7,6.8 7,1.4 9,1.2 9.3,2.7;4.4,9.7 4,4 1,.8;2.3,4.7 4.8,3', '学': '2.4,9.6 3.1,8;5,9.9 5,8;7.8,9.7 6.9,8;1,6.2 1,7.8 9,7.8 9,6.2;3,6 7,6 5,4.6 5,.6 3.8,1;1,3.4 9,3.4', '校': '.4,7 4,7;2.2,9.7 2.2,.4;2.2,6.6 .4,3.6;2.4,6 3.8,4.4;6.8,9.9 6.8,8.2;4.4,8.2 9.5,8.2;6,7.6 4.8,6;7.8,7.6 9.3,6;8.3,5.6 4.4,.5;5.5,5.6 9.5,.5',
     '〒': '1.4,8.5 8.6,8.5;1.4,5.6 8.6,5.6;5,5.6 5,.5', '小': '5,9.6 5,.8 3.7,1.4;2.7,6.6 1.1,3;7.3,6.6 9,3', '一': '1,5 9,5', '二': '2,7.6 8,7.6;1,2.4 9,2.4', '三': '1.6,8.4 8.4,8.4;2.2,5.2 7.8,5.2;1,1.6 9,1.6',
     'S': '8,8.4 6.5,9.4 3.5,9.4 2,8 2.4,6 7.6,4.4 8,2 6.5,.6 3.5,.6 2,1.7', 'U': '2,9.4 2,2.2 3.6,.6 6.4,.6 8,2.2 8,9.4', 'R': '2,.6 2,9.4 6.6,9.4 8,8.2 8,6 6.6,4.9 2,4.9;5,4.9 8.2,.6', 'F': '2,.6 2,9.4 8,9.4;2,5.1 7,5.1', 'B': '2,.6 2,9.4 6.4,9.4 7.6,8.3 7.6,6.2 6.4,5.2 2,5.2;6.4,5.2 8.1,4 8.1,1.8 6.6,.6 2,.6', 'A': '1.5,.6 5,9.4 8.5,.6;2.8,3.6 7.2,3.6',
     'H': '2,.6 2,9.4;8,.6 8,9.4;2,5 8,5', 'O': '3.5,.6 6.5,.6 8,2.2 8,7.8 6.5,9.4 3.5,9.4 2,7.8 2,2.2 3.5,.6', 'T': '1.4,9.4 8.6,9.4;5,9.4 5,.6', 'E': '8,.6 2,.6 2,9.4 8,9.4;2,5.1 7,5.1', 'L': '2,9.4 2,.6 8,.6', 'I': '5,9.4 5,.6', 'C': '8,7.8 6.5,9.4 3.5,9.4 2,7.8 2,2.2 3.5,.6 6.5,.6 8,2.2', 'N': '2,.6 2,9.4 8,.6 8,9.4', 'P': '2,.6 2,9.4 6.6,9.4 8,8.2 8,5.8 6.6,4.6 2,4.6', 'K': '2,.6 2,9.4;8,9.4 2,4.4;4,6 8.2,.6', 'M': '1.4,.6 1.4,9.4 5,3.6 8.6,9.4 8.6,.6', 'W': '1,9.4 3,.6 5,7 7,.6 9,9.4', ' ': ''}
G = {k: [[tuple(map(float, p.split(','))) for p in q.split()] for q in v.split(';') if q] for k, v in G.items()}

class B(M):
    """A model under construction: knows its detail level, hands out window seeds and turns parts to any side of the house."""
    def __init__(s, lod, seed=1, cap=12): M.__init__(s); s.lod, s.r, s.k, s.cap = lod, random.Random(seed), seed * 7, cap
    def on(s, side, d, fn): # fn(q) builds a part on a wall facing +z at z = 0; it is set on the wall at depth d. Local x is world x (f), -x (b), -z (r), +z (l)
        q = B(s.lod); q.r, q.k, q.cap = s.r, s.k, s.cap; fn(q); s.k, s.cap = q.k, q.cap; s.add(q, (0, 0, d) if side in 'fb' else (d, 0, 0), {'f': 0, 'b': PI, 'r': PI / 2, 'l': -PI / 2}[side])
    def bx(s, x0, x1, y0, y1, z0, z1, mat='WOOD', col=OLD, par=0, skip=''): s.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2), mat, col, par, 0, skip)
    def two(s, pts, mat, col, par=0, uv=None, gap=.006): # thin sheet seen from both sides
        p = [V(*a) for a in pts]; n = (p[1] - p[0]).cross(p[2] - p[0]).normalized() * gap; s.poly([a + n for a in p], mat, col, par, uv); s.poly([a - n for a in p[::-1]], mat, col, par, uv and uv[::-1])
    def ball(s, c, r, mat, col, par=0, n=8, k=5, sy=1):
        c = V(*c); vs = [c - V(0, r * sy, 0)] + [c + V(math.cos(6.2832 * i / n) * r * math.sin(PI * j / k), -math.cos(PI * j / k) * r * sy, math.sin(6.2832 * i / n) * r * math.sin(PI * j / k)) for j in range(1, k) for i in range(n)] + [c + V(0, r * sy, 0)]; e = len(vs) - 1
        s.mesh(vs, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n) for j in range(k - 2) for i in range(n)] + [(e, 1 + (k - 2) * n + (i + 1) % n, 1 + (k - 2) * n + i) for i in range(n)], mat, col, par)
    # ---- walls and openings
    def mass(s, x0, x1, z0, z1, y0, y1, kind=3, col=(1, 1, 1), mat='SIDING'): A.walls(s, x0, x1, z0, z1, -2.5 if s.lod == 2 and y0 < 1 else y0, y1, kind, col, mat)
    def base(s, x0, x1, z0, z1, y=.4, mat='CONCRETE', col=CON, par=0, low=-2.5, out=.03):
        if s.lod < 2: s.bx(x0 - out, x1 + out, low, y, z0 - out, z1 + out, mat, col, par, 'd')
    def flat(s, x0, x1, z0, z1, y, mat='ROOF', col=(.6, .6, .6), par=0): s.poly([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], mat, col, par)
    def win(s, x, y, w, h, z=0, fr=ALU, shut=False, sill=True): # centre x, y; on the current wall
        s.k += 1
        if s.lod == 0: A.DETAIL = shut; A.window(s, x, y, z, w, h, 'z', 1, frame=fr, seed=s.k, sill=sill); A.DETAIL = False
        elif s.lod == 1 or s.cap > 0: s.cap -= 1; A.window_flat(s, x, y, z, w, h, 'z', 1, seed=s.k)
    def shop(s, x0, x1, y0, y1, z=.03, fr=DARK, n=None): # lit shop window
        s.k += 1; w = x1 - x0; s.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], 'HOUSEWIN', (1, 1, 1), 63 | 1 << 20, [(s.k * 2.7, 0), (s.k * 2.7 + w, 0), (s.k * 2.7 + w, y1 - y0), (s.k * 2.7, y1 - y0)])
        if s.lod == 0:
            n = n or max(1, round(w / 1.3))
            for k in range(n + 1): s.bx(x0 + w * k / n - .035, x0 + w * k / n + .035, y0, y1, z - .02, z + .06, 'METAL', fr)
            for y in (y0, y1): s.bx(x0 - .035, x1 + .035, y - .04, y + .04, z - .02, z + .07, 'METAL', fr)
    def slide(s, x, y, w=1.75, h=2.0, z=0, col=SLAT, glow=14, bars=True): # wooden sliding door or window with paper or frosted glass behind a lattice
        s.k += 1; s.cap -= 1
        if s.lod == 2 and s.cap < 0: return
        g = glow if s.k % 5 < 3 else 2; s.poly([(x - w / 2, y, z + .022), (x + w / 2, y, z + .022), (x + w / 2, y + h, z + .022), (x - w / 2, y + h, z + .022)], 'SHOJI', (.95, .90, .80), g, [(0, 0), (w, 0), (w, h), (0, h)])
        if s.lod == 0:
            for a, b in ((-w / 2 - .06, -w / 2), (w / 2, w / 2 + .06), (-.035, .035)): s.bx(x + a, x + b, y - .02, y + h + .06, z, z + .09, 'WOOD', col)
            for b in (y - .04, y + h): s.bx(x - w / 2, x + w / 2, b, b + .06, z, z + .085, 'WOOD', col)
            if bars:
                n = int(w / .16)
                for k in range(1, n): s.bx(x - w / 2 + w * k / n - .011, x - w / 2 + w * k / n + .011, y, y + h, z + .03, z + .055, 'WOOD', col, 0, 'bud')
    def lattice(s, x0, x1, y0, y1, z=.03, col=SLAT, step=.11): # fine vertical slats in front of a wall
        if s.lod == 0:
            for k in range(int((x1 - x0) / step) + 1): s.bx(x0 + k * step, x0 + k * step + .03, y0, y1, z, z + .035, 'WOOD', col, 0, 'bud')
            for y in (y0, (y0 + y1) / 2, y1 - .05): s.bx(x0 - .03, x1 + .03, y, y + .05, z - .02, z + .05, 'WOOD', col)
        elif s.lod == 1: s.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], 'SIDING', tuple(c * .9 for c in col), 2, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    def door(s, x, y=.4, col=(.22, .13, .08)):
        if s.lod == 0: s.box((x, y + 1.03, .03), (.50, 1.03, .04), 'METAL', DARK); s.box((x, y + 1.0, .075), (.42, .97, .015), 'WOOD', col); s.box((x + .33, y + 1.0, .105), (.014, .16, .018), 'METAL', (.7, .7, .7)); s.box((x + .74, y + 1.75, .05), (.06, .10, .05), 'EMISSIVE', WARM, 60); s.box((x - .72, y + 1.2, .05), (.15, .11, .05), 'METAL', (.55, .10, .07))
        elif s.lod == 1: s.poly([(x - .5, y, .03), (x + .5, y, .03), (x + .5, y + 2.06, .03), (x - .5, y + 2.06, .03)], 'WOOD', col)
    def step(s, x0, x1, z, y=.4, n=2, d=.3, mat='CONCRETE', col=CON, par=0): # steps in front of a door, z = back edge
        if s.lod < 2:
            for k in range(n): s.bx(x0 - (0 if s.lod else .02 * k), x1 + (0 if s.lod else .02 * k), -.4, y * (n - k) / (n + 1) if n > 1 else y * .5, z, z + d * (k + 1), mat, col, par, 'bd')
    # ---- roofs
    def roof(s, x0, x1, z0, z1, y, rise, over=.6, col=BLACK, mat='KAWARA', style='gable', axis='x', wall=(3, (1, 1, 1)), verge=None, ends=True, trim=SLAT, rafters=False, f=.55, white=False, hipf=.95):
        """Roof over the walls x0..x1, z0..z1 whose tops are at y. style: gable, hip, irimoya (hip with small gables at the top). axis: direction of the ridge. white: red tiles set in white mortar (Okinawa)."""
        if axis == 'z': q = B(s.lod); yt = q.roof(-z1, -z0, x0, x1, y, rise, over, col, mat, style, 'x', wall, verge, ends, trim, rafters, f, white, hipf); s.add(q, rot=PI / 2); return yt
        lod = s.lod; tile = mat == 'KAWARA'; par = 1 if tile else 4 if mat == 'SIDING' else 1 if mat == 'RUST' else 0; vg = over * .6 if verge is None else verge; th = .12 if tile else .07; run = (z1 - z0) / 2; g = rise / run; y += th * .7; zc = (z0 + z1) / 2; R = run + over
        X0, X1 = (x0 - vg, x1 + vg) if style == 'gable' else (x0 - over, x1 + over); ye, yt = y - over * g, y + rise; sl = math.hypot(R, yt - ye); base = col
        if white: col = (.62, .42, .33) if lod < 2 else (.47, .23, .16)
        def slope(q, u): # q: (along, 0 eave .. 1 ridge)
            for sg in (1, -1): p = [(a if sg > 0 else X0 + X1 - a, ye + (yt - ye) * t, zc + sg * R * (1 - t)) for a, t in q]; s.poly(p, mat, col, par, [(a, t * sl) for a, t in q])
        h = 0 if style == 'gable' else min(R * hipf, (X1 - X0) / 2 - .4)
        if style == 'gable': slope([(X0, 0), (X1, 0), (X1, 1), (X0, 1)], 0)
        elif style == 'hip': slope([(X0, 0), (X1, 0), (X1 - h, 1), (X0 + h, 1)], 0)
        else: h = min(R * f * hipf, (X1 - X0) / 2 - .6); slope([(X0, 0), (X1, 0), (X1 - h, f), (X1 - h, 1), (X0 + h, 1), (X0 + h, f)], 0)
        if style != 'gable':
            t = 1 if style == 'hip' else f; yf = ye + (yt - ye) * t; zf = R * (1 - t); s2 = math.hypot(h, yf - ye)
            for sg, X in ((1, X1), (-1, X0)):
                p = [(X, ye, zc + sg * R), (X, ye, zc - sg * R), (X - sg * h, yf, zc - sg * zf), (X - sg * h, yf, zc + sg * zf)]; uv = [(0, 0), (2 * R, 0), (R + zf, s2), (R - zf, s2)]
                if zf < .01: p, uv = p[:3], [(0, 0), (2 * R, 0), (R, s2)]
                s.poly(p, mat, col, par, uv)
                if zf > .01: s.poly([(X - sg * (h + .02), yf - .02, zc + sg * zf), (X - sg * (h + .02), yf - .02, zc - sg * zf), (X - sg * (h + .02), yt, zc)], 'SIDING', wall[1], wall[0], [(0, 0), (2 * zf, 0), (zf, yt - yf)])
            s.poly([(X0, ye - th, z0 - over), (X1, ye - th, z0 - over), (X1, ye - th, z1 + over), (X0, ye - th, z1 + over)], 'WOOD', (.42, .33, .25))
        else:
            for sg in (1, -1): p = [(X0, ye - th, zc + sg * R), (X0, yt - th, zc), (X1, yt - th, zc), (X1, ye - th, zc + sg * R)]; s.poly(p if sg > 0 else p[::-1], 'WOOD', (.42, .33, .25))
            for sg, X, x in ((1, X1, x1), (-1, X0, x0)):
                if wall: p = [(x, y - th, z1), (x, y - th, z0), (x, yt - th, zc)]; s.poly(p if sg > 0 else [p[1], p[0], p[2]], 'SIDING' if len(wall) < 3 else wall[2], wall[1], wall[0], [(0, y), (2 * run, y), (run, yt)])
                if lod < 2:
                    for e in (1, -1):
                        p = [(X, ye, zc + e * R), (X, ye - th * 1.5, zc + e * R), (X, yt - th * 1.5, zc), (X, yt, zc)]; s.poly(p if e * sg > 0 else p[::-1], 'WOOD', trim)
        if lod < 2:
            for sg in (1, -1): s.bx(X0, X1, ye - th * 1.35, ye - .003, zc + sg * R - .02, zc + sg * R + .02, 'WOOD', trim, 0, 'lr' if lod else '')
            if style != 'gable':
                for X in (X0, X1): s.bx(X - .02, X + .02, ye - th * 1.35, ye - .003, zc - R, zc + R, 'WOOD', trim)
            rc = (.80, .78, .73) if white else tuple(c * .82 for c in base); rl, rr = (X0 + h * (style != 'gable'), X1 - h * (style != 'gable'))
            if tile:
                s.bx(rl, rr, yt - .10, yt + .13, zc - .11, zc + .11, mat, rc, 0, 'd'); hips = [] if style == 'gable' else [((X, ye + .03, zc + e * R), (X - sg * h, (yt if style == 'hip' else yf) + .04, zc + e * (0 if style == 'hip' else zf))) for sg, X in ((1, X1), (-1, X0)) for e in (1, -1)]
                n = 6 if lod == 0 else 3
                for a, b in hips: s.cyl(a, b, .10, .10, n, mat, rc, caps=lod == 0)
            if tile and lod == 0:
                s.cyl((rl - .04, yt + .17, zc), (rr + .04, yt + .17, zc), .085, .085, 7, mat, rc)
                for X in (rl, rr): s.box((X, yt + .13, zc), (.05, .24, .19), mat, rc); s.box((X, yt + .40, zc), (.045, .06, .08), mat, rc)
                if style != 'hip':
                    for X in (rl + .06, rr - .06):
                        for e in (1, -1): a = zf if style == 'irimoya' else R; s.cyl((X, (yf if style == 'irimoya' else ye) + .04, zc + e * a), (X, yt + .04, zc), .07, .07, 6, mat, rc, caps=True)
            if tile and lod == 0 and ends and not white: # round tiles closing the eaves
                n = int((X1 - X0) / .27); dy, dz = (yt - ye) / R * .28, .28
                for sg in (1, -1):
                    for k in range(n):
                        x = X0 + (k + .5) * (X1 - X0) / n; P = [(x + a, b) for a, b in ((-.065, -.045), (-.045, .045), (.045, .045), (.065, -.045))]; F = [(a, ye + b, zc + sg * (R + .035)) for a, b in P]; K = [(a, ye + b * .6 + dy, zc + sg * (R - dz)) for a, b in P]; o = sg
                        s.poly(F[::-1][::o], mat, col)
                        for i in range(3): s.poly([F[i + 1], F[i], K[i], K[i + 1]][::-o], mat, col)
            if white: # rows of round red tiles; the mortar shows between them
                st = .30; n = int((X1 - X0) / st)
                for k in range(n):
                    a = X0 + (k + .5) * (X1 - X0) / n; e0 = min(a - X0, X1 - a); t = 1 if style == 'gable' or e0 > h else e0 / h * (1 if style == 'hip' else f)
                    for sg in (1, -1): s.rib((a, ye, zc + sg * (R + .02)), (a, ye + (yt - ye) * t, zc + sg * R * (1 - t)), (sg, 0, 0), base)
                n = int(2 * R / st)
                for k in range(n if style != 'gable' else 0):
                    a = -R + (k + .5) * 2 * R / n; t = min(1 if style == 'hip' else f, (R - abs(a)) / R); hh = h / (1 if style == 'hip' else f)
                    for sg, X in ((1, X1), (-1, X0)): s.rib((X + sg * .02, ye, zc + a), (X - sg * hh * t, ye + (yt - ye) * t, zc + a), (0, 0, -sg), base)
            if rafters and lod == 0:
                n = int((X1 - X0) / .45)
                for k in range(n):
                    x = X0 + (k + .5) * (X1 - X0) / n
                    for sg in (1, -1): a, b = V(x, ye - th - .045, zc + sg * (R - .06)), V(x, ye - th - .045 + g * over * (style == 'gable'), zc + sg * (run - .05)); s.cyl(a, b, .04, .04, 4, 'WOOD', trim, smooth=False)
        return yt
    def rib(s, a, b, u, col): # half-round row of tiles from eave a to top b; u = direction across
        a, b, u = V(*a), V(*b), V(*u) * .075
        if (b - a).length < .15: return
        n = u.cross(b - a).normalized() * .06
        if s.lod: s.poly([a - u + n, a + u + n, b + u + n, b - u + n], 'KAWARA', col); return
        p = [-u, -u * .6 + n, u * .6 + n, u]
        for i in range(3): s.poly([a + p[i], a + p[i + 1], b + p[i + 1], b + p[i]], 'KAWARA', col)
        s.poly([a + q for q in p[::-1]], 'KAWARA', col)
    def shed(s, x0, x1, d, yh, yl, col=BLACK, mat='KAWARA', trim=SLAT, br=0, th=.09, ends=True, cheek=False): # lean-to roof on the current wall, sticking out d
        tile = mat == 'KAWARA'; par = 1 if tile else 4 if mat == 'SIDING' else 1 if mat == 'RUST' else 0; L = math.hypot(d, yh - yl)
        s.poly([(x0, yl, d), (x1, yl, d), (x1, yh, 0), (x0, yh, 0)], mat, col, par, [(x0, 0), (x1, 0), (x1, L), (x0, L)])
        if s.lod == 2: return
        s.poly([(x0, yh - th, 0), (x1, yh - th, 0), (x1, yl - th, d), (x0, yl - th, d)], 'WOOD' if tile else mat, (.42, .33, .25) if tile else tuple(c * .7 for c in col), 0 if tile else par)
        s.bx(x0, x1, yl - th, yl - .003, d - .03, d + .012, 'WOOD' if tile else mat, trim if tile else col, 0, 'b')
        for x, o in ((x0, -1), (x1, 1)): s.poly([(x, yl - th, d), (x, yh - th, 0), (x, yh, 0), (x, yl, d)][::o], 'WOOD' if tile else mat, trim if tile else col)
        if s.lod == 0:
            if tile:
                rc = tuple(c * .82 for c in col); s.bx(x0, x1, yh - .02, yh + .13, -.02, .13, mat, rc)
                for x in (x0 + .06, x1 - .06): s.cyl((x, yl + .04, d), (x, yh + .04, 0), .065, .065, 6, mat, rc)
                n = int((x1 - x0) / .27)
                for k in range(n if ends else 0): x = x0 + (k + .5) * (x1 - x0) / n; s.box((x, yl + .005, d + .0), (.05, .045, .035), mat, col, 0, 0, 'b')
            for k in range(br): x = x0 + .25 + (x1 - x0 - .5) * k / max(1, br - 1); s.cyl((x, yl - th - .03, d - .12), (x, yl - th - .55 - (yh - yl) * .3, .02), .03, .03, 4, 'WOOD' if tile else 'METAL', trim if tile else DARK, smooth=False)
    def awning(s, x, y, w, d=.9, drop=.45, mat='RUST', col=(.42, .24, .15)): # bent sheet over a window, on two iron stays
        s.shed(x - w / 2, x + w / 2, d, y, y - drop, col, mat, th=.035)
        if s.lod == 0:
            for a in (x - w / 2 + .05, x + w / 2 - .05): s.cyl((a, y - drop - .03, d - .05), (a, y - drop - .75, .01), .014, .014, 4, 'METAL', (.25, .13, .08))
    # ---- metalwork and clutter
    def rail(s, pts, h=1.0, y=0, mat='METAL', col=STEEL, step=.14, r=.02, solid=None, posts=1.6): # railing along points (x, z)
        for (ax, az), (bx, bz) in zip(pts, pts[1:]):
            L = math.hypot(bx - ax, bz - az); P = lambda t, q: (ax + (bx - ax) * t, y + q, az + (bz - az) * t)
            if solid: s.two([P(0, .08), P(1, .08), P(1, h - .06), P(0, h - .06)], *solid[:3], uv=[(0, 0), (L, 0), (L, h), (0, h)], gap=.012)
            if s.lod == 2: s.two([P(0, h - .12), P(1, h - .12), P(1, h), P(0, h)], mat, col) if not solid else None; continue
            s.tube([P(0, h), P(1, h)], r * 1.3, 5 if s.lod == 0 else 3, mat, col); n = max(1, round(L / posts))
            for k in range(n + 1): s.cyl(P(k / n, 0), P(k / n, h), r * 1.2, r * 1.2, 5 if s.lod == 0 else 3, mat, col, caps=False)
            if s.lod == 0 and not solid:
                if step:
                    s.tube([P(0, .10), P(1, .10)], r, 4, mat, col); n = int(L / step)
                    for k in range(1, n): s.cyl(P(k / n, .10), P(k / n, h), r * .45, r * .45, 3, mat, col, caps=False)
                else: [s.tube([P(0, h * q), P(1, h * q)], r * .8, 4, mat, col) for q in (.36, .68)]
            elif s.lod == 1 and not solid: s.tube([P(0, h * .5), P(1, h * .5)], r, 3, mat, col)
    def stairs(s, x0, x1, z0, y0, z1, y1, mat='CONCRETE', col=CON, par=0, open=False): # steps running along z from (z0, y0) up to (z1, y1)
        n = max(2, round(abs(y1 - y0) / (.18 if s.lod == 0 else .5))); dz, dy = (z1 - z0) / n, (y1 - y0) / n
        for k in range(n):
            a, b = sorted((z0 + dz * k, z0 + dz * (k + 1) + (0 if open else 0))); t = y0 + dy * (k + 1); s.bx(x0, x1, t - (.05 if open else dy + .25), t, a, b, mat, col, par)
        if open:
            for x in (x0, x1): s.two([(x, y0 - .1, z0), (x, y0 + .18, z0), (x, y1 + .02, z1), (x, y1 - .26, z1)], mat, col, gap=.02)
    def text(s, t, x, y, h, z=.02, mat='METAL', col=DARK, par=0, down=False, w=None, gap=1.08): # painted characters, h high; x, y = middle of the whole word
        n = len(t); w = w or .10 * h
        for i, c in enumerate(t):
            q = .74 if c < '~' else 1; cx, cy = (x, y + ((n - 1) / 2 - i) * h * gap) if down else (x + (i - (n - 1) / 2) * h * gap * q, y)
            for st in G[c]:
                for (a, b), (e, f) in zip(st, st[1:]):
                    p, r = V((a - 5) * h / 10 * q + cx, (b - 5) * h / 10 + cy, z), V((e - 5) * h / 10 * q + cx, (f - 5) * h / 10 + cy, z); d = (r - p).normalized() * w / 2; o = V(-d.y, d.x, 0); s.poly([p - d - o, r + d - o, r + d + o, p - d + o], mat, col, par)
    def board(s, t, x, y, h, w=None, col=(.83, .80, .72), ink=DARK, z=0, down=False, lit=0, d=.05, frame=None): # sign board with characters
        n = len(t); u = h * 1.08 * (.74 if t[0] < '~' else 1); W, H = (h * 1.35, n * h * 1.08 + h * .4) if down else (n * u + h * .5, h * 1.45); W = w or W
        s.bx(x - W / 2, x + W / 2, y - H / 2, y + H / 2, z, z + d, 'METAL', frame or tuple(c * .5 for c in col)); s.poly([(x - W / 2 + .03, y - H / 2 + .03, z + d + .004), (x + W / 2 - .03, y - H / 2 + .03, z + d + .004), (x + W / 2 - .03, y + H / 2 - .03, z + d + .004), (x - W / 2 + .03, y + H / 2 - .03, z + d + .004)], 'EMISSIVE' if lit else 'METAL', col, lit)
        if s.lod < 2: s.text(t, x, y, h, z + d + .012, 'METAL', ink, 0, down)
    def noren(s, x, y, w, h=.75, n=4, col=(.06, .10, .24), ink=(.85, .85, .80), t='', z=.45): # split curtain over an entrance
        if s.lod == 2: return
        if s.lod == 0: s.cyl((x - w / 2 - .12, y + .02, z), (x + w / 2 + .12, y + .02, z), .018, .018, 6, 'WOOD', PALE)
        for k in range(n): a, b = x - w / 2 + w * k / n + .012, x - w / 2 + w * (k + 1) / n - .012; o = s.r.uniform(-.05, .06); s.two([(a, y - h, z + o), (b, y - h, z + o * .5), (b, y, z), (a, y, z)], 'SIDING', col, 6)
        if t and s.lod == 0: s.text(t, x, y - h * .5, h * .55, z + .075, 'SIDING', ink, 6, gap=1.6)
    def lamp(s, x, y, z=.0, r=.16, h=.42, col=(1, .55, .25), glow=26): # paper lantern
        if s.lod == 0: s.ball((x, y, z), r, 'SHOJI', col, glow, 8, 5, h / 2 / r); s.cyl((x, y + h / 2 - .03, z), (x, y + h / 2 + .03, z), r * .55, r * .55, 7, 'METAL', DARK); s.cyl((x, y - h / 2 - .03, z), (x, y - h / 2 + .03, z), r * .55, r * .55, 7, 'METAL', DARK); s.cyl((x, y + h / 2, z), (x, y + h / 2 + .2, z), .008, .008, 3, 'METAL', DARK)
        elif s.lod == 1: s.box((x, y, z), (r * .8, h / 2, r * .8), 'SHOJI', col, glow)
    def bulb(s, x, y, z, w=.10): s.box((x, y, z), (w, .06, w * .8), 'EMISSIVE', WARM, 70) if s.lod < 2 else None
    def ac(s, x, y=0, z=.24): # air conditioner; y > 1: on wall brackets
        if s.lod == 0:
            A.DETAIL = False; A.aircon(s, x, y, z, 0); s.tube([V(x + .42, y + .5, z - .08), V(x + .52, y + .9, .05), V(x + .52, y + 2.0, .05)], .03, 5, 'METAL', (.75, .73, .68))
            if y > 1: [s.box((x + a, y - .03, .2), (.02, .02, .2), 'METAL', (.45, .30, .22)) for a in (-.28, .28)]
        elif s.lod == 1: s.box((x, y + .32, z), (.40, .27, .15), 'METAL', (.74, .74, .70))
    def pipe(s, x, y0, y1, z=.07, col=(.55, .53, .49)): s.cyl((x, y0, z), (x, y1, z), .035, .035, 6, 'METAL', col, caps=False) if s.lod == 0 else None
    def gas(s, x, z=.24): # propane bottles
        if s.lod == 0:
            for k in (0, .4): s.cyl((x + k, 0, z), (x + k, 1.12, z), .17, .17, 9, 'METAL', (.62, .62, .60)); s.cyl((x + k, 1.12, z), (x + k, 1.24, z), .17, .07, 9, 'METAL', (.62, .62, .60)); s.tube([V(x + k, 1.3, z), V(x + k, 1.5, .03)], .012, 4, 'METAL', DARK)
            s.box((x + .2, 1.55, .06), (.16, .12, .07), 'METAL', (.55, .55, .52))
    def aerial(s, x, y, z): # TV aerial on a ridge
        if s.lod == 0:
            s.cyl((x, y - .6, z), (x, y + 1.9, z), .018, .018, 4, 'GALV')
            for k in range(6): s.box((x, y + 1.8, z - .45 + k * .18), (.30 - .03 * k, .007, .007), 'GALV')
            s.box((x, y + 1.8, z), (.008, .008, .52), 'GALV')
    def crate(s, x, y, z, rot=0, col=(.12, .24, .36), n=1): # stack of fish boxes
        if s.lod == 2: return
        q = B(s.lod)
        for k in range(n):
            h = k * .27; q.bx(-.36, .36, h, h + .25, -.23, .23, 'METAL', col, 0, 'd')
            if s.lod == 0: q.bx(-.38, .38, h + .20, h + .26, -.25, .25, 'METAL', tuple(c * 1.15 for c in col), 0, 'd')
        if s.lod == 0: q.poly([(-.31, n * .27, .18), (.31, n * .27, .18), (.31, n * .27, -.18), (-.31, n * .27, -.18)], 'METAL', tuple(c * .25 for c in col))
        s.add(q, (x, y, z), rot)
    def floats(s, x, y, z, n=5, r=.13, col=None, lean=.0): # bunch of net floats hanging on a wall
        if s.lod == 0:
            for k in range(n): a = s.r.uniform(-.24, .24); s.ball((x + a, y - k * r * 1.35, z + s.r.uniform(0, .10)), r * s.r.uniform(.85, 1.1), 'METAL', col or s.r.choice(FLOAT), 0, 7, 4)
            s.cyl((x, y + .35, z - .02), (x, y - n * r, z), .012, .012, 3, 'WOOD', PALE)
        elif s.lod == 1: s.box((x, y - n * r * .5, z + .04), (.2, n * r * .7, .12), 'METAL', col or FLOAT[1])
    def rope(s, x, y, z, r=.26, n=3, col=(.52, .42, .26)):
        if s.lod == 0:
            for k in range(n): s.tube([V(x + math.cos(i * PI / 5) * (r - k * .02), y + .03 + k * .05, z + math.sin(i * PI / 5) * (r - k * .02)) for i in range(11)], .028, 4, 'WOOD', col)
    def net(s, x0, x1, y0, y1, z, col=(.05, .22, .20), st=.32, sag=.12, fl=True): # hanging net: crossing strands
        if s.lod: s.two([(x0, y0, z), (x1, y0, z), (x1, y1 - sag, z), (x0, y1 - sag, z)], 'SIDING', col, 6) if s.lod == 1 else None; return
        W, H = x1 - x0, y1 - y0; f = lambda x: y1 - sag * math.sin((x - x0) / W * PI); n = int((W + H) / st)
        for k in range(1, n):
            for sg in (1, -1):
                a, b = max(0, k * st - H), min(W, k * st); p, q = (a, k * st - a), (b, k * st - b)
                if sg < 0: p, q = (W - p[0], p[1]), (W - q[0], q[1])
                P, Q = V(x0 + p[0], y0 + p[1], z), V(x0 + q[0], y0 + q[1], z); P.y, Q.y = min(P.y, f(P.x)), min(Q.y, f(Q.x)); s.cyl(P, Q, .012, .012, 3, 'SIDING', col, 6, False)
        P = [V(x0 + W * k / 6, f(x0 + W * k / 6), z) for k in range(7)]; s.tube(P, .022, 4, 'WOOD', (.6, .5, .3))
        if fl: [s.ball(P[k] + V(0, -.02, .03), .07, 'METAL', FLOAT[1], 0, 6, 4) for k in range(7)]
    def wash(s, x0, x1, y, z): # washing on a pole
        if s.lod == 0:
            s.cyl((x0, y, z), (x1, y, z), .014, .014, 5, 'GALV'); x = x0 + .15
            while x < x1 - .5: w, h = s.r.uniform(.26, .55), s.r.uniform(.35, .75); s.bx(x, x + w, y - h, y + .012, z - .012, z + .012, 'SIDING', s.r.choice(CLOTH), 6); x += w + s.r.uniform(.05, .2)
    def surf(s, x, y, z, L=2.5, w=.27, lean=.12, rot=0, col=WHITE, band=(.8, .25, .08), n=7): # surfboard standing on its tail
        if s.lod: q = B(s.lod); q.two([(-w * .4, 0, 0), (w * .4, 0, 0), (w, L * .5, -lean * L * .5), (w * .5, L * .92, -lean * L * .9), (-w * .5, L * .92, -lean * L * .9), (-w, L * .5, -lean * L * .5)], 'METAL', tuple(a * .7 + b * .3 for a, b in zip(col, band)), gap=.03); s.add(q, (x, y, z), rot); return
        q = M(); o = [(w * math.sin(PI * min(1, (k / n) ** .8 * .94 + .06)) ** .62, L * k / n) for k in range(n)] + [(0, L)]; o = [(-a, b) for a, b in o] + [(a, b) for a, b in o[:-1][::-1]]; o = o[::-1]; c = [(a, b, 0) for a, b in o]
        z0 = lambda b: -lean * b + .10 * (b / L) ** 3; F, K = [(a, b, z0(b) + .035) for a, b, _ in c], [(a, b, z0(b) - .035) for a, b, _ in c]; q.poly(F, 'METAL', col) if s.lod else None; m = len(F)
        if not s.lod: # strips, because the board is bent
            k = len(o) // 2; Lf, Rt = [p for p in F if p[0] < 0 or p[1] == L], [p for p in F if p[0] > 0 or p[1] == L]; Lf.sort(key=lambda p: p[1]); Rt.sort(key=lambda p: p[1])
            for i in range(len(Lf) - 1):
                a = [Lf[i], Rt[i], Rt[i + 1], Lf[i + 1]]; a = a[:3] if Rt[i + 1] == Lf[i + 1] else a; q.poly(a, 'METAL', band if i in (2, 3) else col); q.poly([(p[0], p[1], p[2] - .07) for p in a[::-1]], 'METAL', col)
        else: q.poly(K[::-1], 'METAL', col)
        for i in range(m): j = (i + 1) % m; q.poly([F[j], F[i], K[i], K[j]], 'METAL', col)
        s.add(q, (x, y, z), rot)
    def pole(s, x, z, y0, y1, r=.09, mat='WOOD', col=OLD, n=7): s.cyl((x, y0, z), (x, y1, z), r, r * .92, n if s.lod == 0 else 4, mat, col, caps=s.lod == 0, smooth=s.lod == 0)
    def table(s, x, z, y=0, col=TEAK, chairs=2, top=(.8, .8, .78)):
        s.cyl((x, y + .70, z), (x, y + .74, z), .38, .38, 10 if s.lod == 0 else 5, 'METAL', top); s.cyl((x, y, z), (x, y + .70, z), .03, .03, 5 if s.lod == 0 else 3, 'METAL', DARK, caps=False)
        for k in range(chairs if s.lod == 0 else 0):
            a = s.r.uniform(-.3, .3) + k * 2 * PI / chairs; q = M(); q.box((0, .44, 0), (.20, .02, .20), 'WOOD', col); q.box((0, .68, -.20), (.20, .16, .015), 'WOOD', col); [q.box((i, .21, j), (.016, .21, .016), 'METAL', DARK) for i in (-.18, .18) for j in (-.18, .18)]; s.add(q, (x - math.sin(a) * .62, y, z - math.cos(a) * .62), a)
    def shade(s, x, z, y=0, r=1.25, h=2.25, col=(.85, .84, .80), alt=None, n=8, tilt=0): # parasol
        alt = alt or col; s.cyl((x, y, z), (x, y + h + .05, z), .025, .025, 6 if s.lod == 0 else 3, 'WOOD', PALE, caps=False); t = V(x + tilt, y + h, z); e = [V(x + math.cos(i * 2 * PI / n) * r, y + h - .42 - tilt * math.cos(i * 2 * PI / n) * .5, z + math.sin(i * 2 * PI / n) * r) for i in range(n)]
        for i in range(n):
            a, b, c = e[i], e[(i + 1) % n], alt if i & 1 else col; s.poly([b, a, t], 'SIDING', c, 6); s.poly([a, b, t - V(0, .03, 0)], 'SIDING', tuple(q * .8 for q in c), 6)
            if s.lod == 0: s.two([a - V(0, .16, 0), a, b, b - V(0, .16, 0)], 'SIDING', c, 6)

# ============================================================ fishing houses
def fish1(lod): # one storey under a broad black roof, weathered boards, lattice front
    m = B(lod, 3, 9); W, D = 3.7, 6.8; m.base(-W, W, -D, 0, .35); m.mass(-W, W, -D, 0, .35, 2.75, 2, OLD); yt = m.roof(-W, W, -D, 0, 2.75, 1.75, .75, BLACK, wall=(2, OLD), rafters=True)
    def front(q):
        q.slide(-.2, .42, 1.75, 1.95); q.lattice(1.15, 3.35, .75, 2.35); q.win(-2.3, 1.65, 1.5, 1.15, fr=BRONZE); q.floats(-3.35, 2.1, .12, 6)
        if lod < 2:
            for x in (-W + .06, -1.3, 1.0, W - .06): q.bx(x - .06, x + .06, .35, 2.75, 0, .035, 'WOOD', SLAT)
            q.bx(-W, W, 2.38, 2.50, .0, .045, 'WOOD', SLAT); q.bx(-.05 - 1.1, .85, -.4, .30, .02, .62, 'CONCRETE', CON, 0, 'bd'); q.bx(1.2, 3.3, .42, .47, .10, .52, 'WOOD', PALE); [q.bx(x - .03, x + .03, 0, .42, .3, .36, 'WOOD', PALE) for x in (1.35, 3.15)]
        q.crate(-2.9, 0, .55, .1, n=3); q.crate(-2.05, 0, .5, -.15, (.60, .58, .52), 2); q.rope(2.2, .47, .32); q.bulb(-.2, 2.52, .12)
    m.on('f', 0, front); m.on('r', W, lambda q: (q.win(2.0, 1.7, 1.1, .9, fr=BRONZE), q.win(4.9, 1.7, .75, .75, fr=BRONZE), q.ac(3.4), q.pipe(.3, .1, 2.6), q.gas(5.8))); m.on('l', -W, lambda q: (q.win(-2.4, 1.7, 1.1, .9, fr=BRONZE), q.pipe(-6.5, .1, 2.6), q.win(-5.0, 1.8, .6, .6, fr=BRONZE))); m.on('b', -D, lambda q: (q.win(1.6, 1.7, 1.2, .9, fr=BRONZE), q.door(-1.5, .35)))
    m.aerial(2.2, yt, -D / 2); return m
def fish2(lod): # two storeys, plaster above, tarred boards below, blue-grey tiles and a tiled lean-to over the shop floor
    m = B(lod, 5, 11); W, D = 3.2, 8.4; m.base(-W, W, -D, 0, .35); m.mass(-W, W, -D, 0, .35, 3.0, 2, TAR); m.mass(-W + .02, W - .02, -D + .02, -.02, 3.0, 5.55, 3, (1, .98, .94)); yt = m.roof(-W, W, -D, 0, 5.55, 1.9, .65, BLUE, ends=lod == 0); 
    def front(q):
        q.shed(-W - .25, W + .25, .95, 3.25, 2.75, BLUE, br=4); q.win(-1.5, 4.35, 1.75, 1.25, -.02, BRONZE, True); q.win(1.5, 4.35, 1.75, 1.25, -.02, BRONZE, True); q.slide(1.5, .42, 1.75, 1.95); q.lattice(-2.9, .3, .55, 2.45); q.bulb(1.5, 2.55, .2)
        if lod < 2: q.bx(-W, W, 2.93, 3.05, -.01, .04, 'WOOD', SLAT); q.bx(-W, W, 5.3, 5.42, -.02, .03, 'WOOD', SLAT); q.step(.5, 2.5, 0, .4, 1, .55)
        q.noren(1.5, 2.45, 1.7, .55, 4, (.07, .12, .28), t='丸', z=.30); q.wash(-2.4, -.4, 5.05, .42); q.crate(-2.6, 0, .45, 0, (.62, .60, .55), 4); q.crate(-1.8, 0, .42, .2, (.12, .24, .36), 2); q.rope(-.6, 0, .5)
    m.on('f', 0, front)
    for sd, x in (('r', W), ('l', -W)):
        g = 1 if sd == 'r' else -1; m.on(sd, x, lambda q: (q.win(g * 2.2, 4.4, 1.1, 1.0, -.02, BRONZE), q.win(g * 5.9, 4.4, 1.1, 1.0, -.02, BRONZE), q.win(g * 3.6, 1.7, .8, .8, fr=BRONZE), q.pipe(g * .3, .1, 5.4), q.ac(g * 5.6) if g > 0 else q.gas(-7.2)))
    m.on('b', -D, lambda q: (q.win(1.2, 4.4, 1.5, 1.0, -.02, BRONZE), q.win(-1.2, 1.8, 1.1, .9, fr=BRONZE), q.shed(-W, W, .8, 3.1, 2.75, (.38, .38, .36), 'SIDING', ends=False) if lod < 2 else None)); m.aerial(-1.9, yt, -D / 2); return m
def fish3(lod): # deep and narrow, gable to the street, red tiles, charred boards, balcony for drying
    m = B(lod, 8, 9); W, D = 2.75, 9.4; m.base(-W, W, -D, 0, .3); m.mass(-W, W, -D, 0, .3, 5.35, 2, TAR); yt = m.roof(-W, W, -D, 0, 5.35, 1.7, .55, RED, axis='z', wall=(3, (.95, .92, .86)), verge=.7)
    def front(q):
        q.win(-1.2, 4.25, 1.7, 1.75, fr=ALU); q.win(1.35, 4.5, 1.1, 1.1, fr=ALU); q.shed(-W - .1, W + .1, 1.0, 3.1, 2.72, (.40, .24, .16), 'RUST', br=3); q.slide(1.35, .36, 1.7, 1.95, col=OLD); q.win(-1.25, 1.6, 1.7, 1.3, fr=ALU)
        if lod < 2:
            q.bx(-2.6, .15, 3.12, 3.22, .02, 1.05, 'WOOD', OLD); q.rail([(-2.55, .05), (-2.55, 1.0), (.1, 1.0), (.1, .05)], .95, 3.22, 'WOOD', OLD, .16, .022); q.bx(-W - .01, W + .01, 5.18, 5.36, -.01, .05, 'WOOD', SLAT); q.step(.5, 2.2, 0, .4, 1, .5)
            if lod == 0: q.bx(-.09, .09, 5.3, 6.75, 0, .05, 'WOOD', SLAT); q.floats(-2.4, 2.3, .15, 5); q.lamp(.35, 2.25, .5, glow=20)
        q.wash(-2.3, 0, 4.9, .75); q.crate(-1.9, 0, .4, 0, (.55, .53, .48), 2); q.crate(-1.0, 0, .45, .12, (.12, .24, .36), 3)
    m.on('f', 0, front)
    for sd, x, g in (('r', W, 1), ('l', -W, -1)): m.on(sd, x, lambda q: (q.win(g * 2.4, 4.4, 1.1, 1.0), q.win(g * 6.6, 4.4, 1.1, 1.0), q.win(g * 5.0, 1.7, .9, .9), q.pipe(g * 9.1, .1, 5.2), q.ac(g * 3.4) if g < 0 else q.gas(6.4)))
    m.on('b', -D, lambda q: (q.win(0, 4.4, 1.5, 1.0), q.door(1.2, .3))); m.aerial(0, yt, -6.6); return m
def fish4(lod): # L-shaped cottage: hipped red roof, a wing towards the street, rusty shed at the side
    m = B(lod, 12, 5); m.base(-4.4, 2.4, -7.6, -1.6, .35); m.mass(-4.4, 2.4, -7.6, -1.6, .35, 2.8, 3, (.97, .93, .86)); m.base(-4.4, -.9, -1.6, 0, .35); m.mass(-4.4, -.9, -1.6, 0, .35, 2.8, 3, (.97, .93, .86)); yt = m.roof(-4.4, 2.4, -7.6, -1.6, 2.8, 1.75, .65, RED, style='hip')
    m.roof(-4.4, -.9, -4.0, 0, 2.8, 1.02, .5, RED, axis='z', wall=(3, (.97, .93, .86)), verge=.45) # the ridge of the wing dies into the hip
    m.mass(2.4, 4.4, -7.2, -2.4, 0, 2.3, 4, (.42, .44, .42)); m.on('r', 2.42, lambda q: q.shed(2.3, 7.3, 2.25, 2.72, 2.32, (.42, .25, .16), 'RUST'))
    def wing(q):
        q.win(-2.65, 1.7, 1.75, 1.35, fr=BRONZE, shut=True)
        if lod < 2: q.bx(-4.41, -.89, .35, 1.0, -.01, .03, 'SIDING', OLD, 2); q.bx(-3.7, -1.6, 2.48, 2.53, 0, .45, 'METAL', (.30, .17, .11))
        q.floats(-4.1, 2.2, .10, 4); q.crate(-1.4, 0, .4, .1, (.60, .57, .5), 3)
    m.on('f', 0, wing); m.on('f', -1.6, lambda q: (q.slide(.6, .42, 1.75, 1.95), q.bulb(.6, 2.55, .1), q.step(-.4, 1.6, 0, .4, 1, .7), q.win(1.95, 1.8, .6, .9, fr=BRONZE)))
    m.on('f', -2.4, lambda q: (q.slide(3.4, .05, 1.5, 1.95, col=OLD, glow=1), q.rope(4.0, 0, .5))); m.on('r', 4.4, lambda q: q.net(3.0, 6.6, .3, 2.0, .10)); m.on('l', -4.4, lambda q: (q.win(-2.2, 1.7, 1.1, 1.0, fr=BRONZE), q.win(-5.6, 1.7, 1.1, 1.0, fr=BRONZE), q.ac(-4.0), q.pipe(-7.3, .1, 2.7))); m.on('b', -7.6, lambda q: (q.win(2.6, 1.7, 1.5, 1.0, fr=BRONZE), q.win(-.6, 1.8, .8, .8, fr=BRONZE), q.gas(.6)))
    if lod == 0: A.pot(m, .0, -.7, 1.1, m.r); A.pot(m, .45, -.55, .8, m.r)
    m.aerial(-1.5, yt, -4.6); return m
def fish5(lod): # the cream house beside the level crossing: thin black eaves, rusty awnings, old retaining wall
    m = B(lod, 15, 12); W, D = 3.6, 7.6; C = (1.0, .96, .86); m.base(-W, W, -D, 0, .4); m.mass(-W, W, -D, 0, .4, 5.7, 3, C); yt = m.roof(-W, W, -D, 0, 5.7, 1.15, .6, GREY, style='hip', hipf=.98)
    def front(q):
        q.win(-1.7, 4.45, 1.7, 1.25, shut=True); q.win(1.75, 4.45, 1.7, 1.25, shut=True); q.awning(-1.7, 5.45, 2.2, .7, .25); q.awning(1.75, 5.45, 2.2, .7, .25); q.shed(-W - .1, W + .1, .55, 3.12, 2.92, GREY, br=0); q.win(-1.75, 1.75, 1.9, 1.3); q.awning(-1.75, 2.72, 2.5, 1.0, .5); q.door(1.5, .4); q.awning(1.5, 2.85, 1.7, .95, .3, 'METAL', (.20, .19, .18)); q.step(.8, 2.2, 0, .4, 2, .3); q.pipe(W - .15, .2, 5.5); q.ac(-3.0, 3.35, .25)
    m.on('f', 0, front)
    m.on('r', W, lambda q: (q.win(2.0, 4.45, 1.5, 1.2), q.awning(2.0, 5.35, 2.0, .75, .3), q.win(5.6, 4.45, 1.1, 1.0), q.shed(.6, 7.0, 1.15, 3.0, 2.2, (.42, .24, .15), 'RUST', br=4), q.win(2.4, 1.5, 1.6, 1.0), q.win(5.4, 1.5, .8, .8), q.pipe(7.3, .2, 5.5)))
    m.on('l', -W, lambda q: (q.win(-2.2, 4.45, 1.5, 1.2), q.awning(-2.2, 5.35, 2.0, .75, .3), q.win(-5.4, 4.45, 1.1, 1.0), q.win(-3.6, 1.8, 1.1, 1.0), q.ac(-5.6), q.gas(-7.2), q.pipe(-.3, .2, 5.5))); m.on('b', -D, lambda q: (q.win(1.5, 4.45, 1.5, 1.0), q.win(-1.5, 4.45, .8, 1.0), q.win(1.5, 1.75, 1.1, 1.0)))
    if lod < 2:
        for a, b in ((-3.7, -.1),): m.bx(a, b, -2.5, 1.15, 1.08, 1.26, 'CONCRETE', (.42, .39, .34)); m.bx(a - .03, b + .03, 1.15, 1.23, 1.04, 1.30, 'CONCRETE', (.36, .34, .30)); m.bx(a, a + .18, -2.5, 1.15, 0, 1.08, 'CONCRETE', (.42, .39, .34))
    if lod == 0: [A.pot(m, -3.2 + k * .5, .62, m.r.uniform(.8, 1.3), m.r) for k in range(4)]; m.box((-.0, 1.05, 1.17), (.10, .35, .13), 'METAL', (.55, .08, .06))
    m.aerial(-1.0, yt, -D / 2); return m
def fish6(lod): # very narrow house: boat store below, living floor above, sheet-metal sides, crooked balcony
    m = B(lod, 18, 9); W, D = 2.15, 9.0; S = (.46, .50, .50); m.base(-W, W, -D, 0, .12)
    m.mass(-W, W, -D, 0, .12, 6.1, 4, S); m.bx(-W + .15, W - .15, .16, 2.75, .0, .02, 'METAL', (.02, .02, .022), 0, 'b') if lod == 1 else None; yt = m.roof(-W, W, -D, 0, 6.1, 1.3, .45, BLUE, style='irimoya', axis='z', wall=(2, TAR))
    def front(q):
        if lod < 2: q.bx(-W - .01, W + .01, 2.78, 6.1, -.02, .03, 'SIDING', OLD, 2)
        if lod == 2: q.poly([(-W, 2.78, .03), (W, 2.78, .03), (W, 6.1, .03), (-W, 6.1, .03)], 'SIDING', OLD, 2); q.poly([(-W + .15, .1, .03), (W - .15, .1, .03), (W - .15, 2.7, .03), (-W + .15, 2.7, .03)], 'METAL', (.02, .02, .022))
        q.win(-.95, 4.45, 1.5, 1.7, .03); q.win(1.05, 4.7, 1.1, 1.2, .03)
        if lod < 2: q.bx(-W, W, 2.95, 3.05, .03, .95, 'WOOD', OLD); q.rail([(-W + .05, .05), (-W + .05, .92), (W - .05, .92), (W - .05, .05)], 1.0, 3.05, 'METAL', (.36, .22, .15), .15); [q.cyl((x, 2.95, .85), (x, 2.1, .02), .035, .035, 4, 'WOOD', OLD, smooth=False) for x in (-W + .2, W - .2)]
        if lod == 0: # half-open roller shutter with the bow of a skiff behind
            q.poly([(-W + .15, .16, .012), (W - .15, .16, .012), (W - .15, 2.7, .012), (-W + .15, 2.7, .012)], 'METAL', (.018, .018, .02)); q.bx(-W + .12, W - .12, 1.75, 2.72, .02, .06, 'SIDING', (.55, .56, .52), 4); q.bx(-W + .1, W - .1, 1.70, 1.77, .01, .09, 'METAL', STEEL); [q.bx(x - .06, x + .06, .1, 2.78, 0, .10, 'WOOD', SLAT) for x in (-W + .09, W - .09)]
            q.crate(-1.35, .12, .35, 0, (.12, .24, .36), 3); q.crate(1.3, .12, .35, .1, (.50, .28, .11), 2); q.crate(.5, .12, .34, 0, (.6, .58, .52), 2); q.floats(1.75, 1.6, .16, 4)
        q.wash(-1.8, 1.8, 5.2, .75)
    m.on('f', 0, front)
    for sd, x, g in (('r', W, 1), ('l', -W, -1)): m.on(sd, x, lambda q: (q.win(g * 2.6, 4.6, 1.1, 1.0), q.win(g * 6.2, 4.6, 1.1, 1.0), q.win(g * 6.8, 1.8, .8, .8), q.pipe(g * 8.7, .1, 6.0), q.ac(g * 4.4) if g > 0 else None))
    m.on('b', -D, lambda q: (q.win(0, 4.6, 1.5, 1.0), q.door(-.9, .12))); return m
def fish7(lod): # broad merchant's house: irimoya roof, white upper walls with dark beams, long tiled lean-to, storehouse beside it
    m = B(lod, 21, 4); m.base(-5.2, 2.6, -8.2, 0, .35); m.mass(-5.2, 2.6, -8.2, 0, .35, 3.0, 2, TAR); m.mass(-5.18, 2.58, -8.18, -.45, 3.0, 5.3, 3, (1, .99, .96)); yt = m.roof(-5.2, 2.6, -8.2, -.45, 5.3, 2.1, .8, BLACK, style='irimoya')
    m.base(2.9, 5.4, -6.6, -.6, .5, 'STONE', (.55, .53, .49), 3); m.mass(2.9, 5.4, -6.6, -.6, .5, 4.1, 1, (1, 1, .98)); m.roof(2.9, 5.4, -6.6, -.6, 4.1, 1.05, .4, GREY, axis='z', wall=(1, (1, 1, .98)))
    def front(q):
        q.shed(-5.6, 3.0, 1.0, 3.35, 2.72, BLACK, br=0); q.slide(-1.3, .42, 2.4, 2.0); q.lattice(-4.95, -2.85, .5, 2.5); q.lattice(.25, 2.4, .5, 2.5); q.noren(-1.3, 2.5, 2.3, .7, 5, (.36, .13, .07), t='魚', z=.55); q.step(-2.6, 0, 0, .4, 1, .6)
        if lod < 2: [q.bx(x - .07, x + .07, 0 if lod else -.2, 2.75, .86, 1.0, 'WOOD', SLAT) for x in (-5.4, -2.75, .15, 2.8)]
        q.lamp(-3.0, 2.15, .8); q.lamp(.4, 2.15, .8); q.crate(1.6, 0, .55, 0, (.60, .57, .5), 3)
    m.on('f', 0, front)
    def up(q):
        for x in (-3.7, -1.3, 1.1): q.win(x, 4.3, 1.8, 1.1, .0, BRONZE)
        if lod < 2:
            for x in (-5.12, -2.5, -.1, 2.52): q.bx(x - .07, x + .07, 3.0, 5.3, 0, .05, 'WOOD', SLAT)
            q.bx(-5.18, 2.58, 4.98, 5.12, 0, .06, 'WOOD', SLAT)
    m.on('f', -.45, up); m.on('f', -.6, lambda q: (q.door(4.15, .5, (.10, .09, .085)), q.win(4.15, 3.4, .7, .7, fr=DARK), q.step(3.6, 4.7, 0, .5, 1, .5)))
    if lod < 2: m.on('f', -.6, lambda q: [q.bx(2.88, 5.42, .5, 1.6, -.01, .025, 'SIDING', TAR, 2)])
    m.on('r', 5.4, lambda q: (q.win(3.6, 3.2, .7, .7, fr=DARK), q.gas(5.4))); m.on('l', -5.2, lambda q: (q.win(-2.5, 4.3, 1.1, 1.0, .0, BRONZE), q.win(-6.0, 4.3, 1.1, 1.0, .0, BRONZE), q.win(-4.0, 1.7, 1.1, 1.0, fr=BRONZE), q.ac(-5.6), q.pipe(-7.9, .1, 5.2))); m.on('b', -8.2, lambda q: (q.win(3.4, 4.3, 1.5, 1.0, fr=BRONZE), q.win(0, 4.3, 1.5, 1.0, fr=BRONZE), q.win(2.6, 1.7, 1.5, 1.0, fr=BRONZE), q.door(-.5, .35))); return m

# ============================================================ Okinawa
def shisa(m, x, y, z, rot=0): # guardian lion of red clay
    q = M(); c = (.50, .20, .11)
    if m.lod: m.box((x, y + .22, z), (.13, .22, .15), 'ROCK', c); return
    q.box((0, .05, 0), (.17, .05, .22), 'ROCK', c); q.cyl((0, .10, -.08), (0, .36, .04), .14, .10, 7, 'ROCK', c); q.cyl((0, .40, .02), (0, .42, .17), .14, .12, 8, 'ROCK', c); q.box((0, .36, .20), (.07, .03, .03), 'ROCK', (.8, .75, .65)); [q.cyl((i, .10, .13), (i, .32, .10), .035, .04, 5, 'ROCK', c) for i in (-.08, .08)]; [q.box((i, .55, .04), (.03, .04, .02), 'ROCK', c) for i in (-.09, .09)]; q.cyl((0, .2, -.18), (0, .5, -.22), .05, .02, 5, 'ROCK', c); m.add(q, (x, y, z), rot)
CORAL = (.66, .62, .54)
def coralwall(m, x0, x1, z, h=1.25, t=.28): # dry-stone wall with a loose top course
    m.bx(x0, x1, -2.5, h, z - t, z + t, 'STONE', CORAL, 3, 'd')
    if m.lod == 0:
        x = x0 + .1
        while x < x1 - .25: w = m.r.uniform(.14, .26); m.box((x + w, h + .03, z + m.r.uniform(-.08, .08)), (w, m.r.uniform(.06, .12), .20), 'ROCK', CORAL, 0, m.r.uniform(-.25, .25)); x += 2 * w + .02
def oki1(lod): # low house with a deep red-and-white hip roof, open veranda, coral walls and a screen wall behind the gate
    m = B(lod, 25, 5); W = 5.0; z1, z0 = -4.0, -11.0; m.base(-W, W, z0, z1, .5, 'STONE', CORAL, 3); m.mass(-W, W, z0, z1, .5, 2.85, 2, BROWN); yt = m.roof(-W, W, z0, z1, 2.85, 2.35, 1.25, (.46, .15, .075), style='hip', white=True)
    def front(q):
        for k, x in enumerate((-3.7, -1.25, 1.25, 3.7)): q.slide(x, .55, 2.0, 1.95, glow=18)
        if lod < 2:
            q.bx(-W, W, .42, .5, 0, .95, 'WOOD', TEAK); [q.pole(x, .95, -.1, 2.7, .08, 'WOOD', OLD) for x in (-W + .1, -2.5, 0, 2.5, W - .1)]; [q.bx(x - .07, x + .07, .5, 2.7, 0, .06, 'WOOD', SLAT) for x in (-W + .07, -2.48, 0, 2.48, W - .07)]
            q.bx(-1.0, 1.0, -.2, .22, .95, 1.35, 'STONE', CORAL, 3)
        q.lamp(-2.5, 2.35, .6); q.lamp(2.5, 2.35, .6)
    m.on('f', z1, front); m.on('r', W, lambda q: (q.win(6.0, 1.8, 1.1, 1.0, fr=BRONZE), q.win(9.0, 1.8, 1.1, 1.0, fr=BRONZE), q.ac(7.5))); m.on('l', -W, lambda q: (q.slide(-6.2, .55, 1.8, 1.9), q.win(-9.2, 1.8, 1.1, 1.0, fr=BRONZE), q.gas(-10.4))); m.on('b', z0, lambda q: (q.win(2.5, 1.8, 1.5, 1.0, fr=BRONZE), q.door(-1, .5), q.win(-3.2, 1.9, .8, .8, fr=BRONZE)))
    if lod < 2:
        for a, b in ((-6.2, -1.4), (1.4, 6.2)): coralwall(m, a, b, -.28)
        for x in (-6.2 + .28, 6.2 - .28): m.on('r' if x > 0 else 'l', x, lambda q: coralwall(q, *((.56, 8.0) if x > 0 else (-8.0, -.56)), 0, 1.15))
        m.bx(-1.5, 1.5, -.5, 1.45, -2.15, -1.8, 'STONE', CORAL, 3); [shisa(m, x, 1.25, -.28) for x in (-1.75, 1.75)]; shisa(m, 1.2, yt - 1.95, z1 + .35) if lod == 0 else None
    else:
        for a, b in ((-6.2, -1.4), (1.4, 6.2)): m.poly([(a, -.5, 0), (b, -.5, 0), (b, 1.25, 0), (a, 1.25, 0)], 'STONE', CORAL, 3)
    return m
def oki2(lod): # farm house in two parts: main hall and kitchen, both with red-and-white roofs, white plaster and a stone well yard
    m = B(lod, 28, 4); m.base(-5.6, 1.8, -7.6, -.0, .45, 'STONE', CORAL, 3); m.mass(-5.6, 1.8, -7.6, 0, .45, 2.8, 3, (1, .98, .93)); yt = m.roof(-5.6, 1.8, -7.6, 0, 2.8, 2.5, .95, (.42, .13, .07), style='irimoya', white=True, wall=(3, (.9, .88, .82)))
    m.base(3.4, 6.4, -6.6, -1.6, .3, 'STONE', CORAL, 3); m.mass(3.4, 6.4, -6.6, -1.6, .3, 2.45, 2, OLD); m.roof(3.4, 6.4, -6.6, -1.6, 2.45, 1.35, .7, (.50, .18, .09), style='gable', axis='z', white=True, wall=(2, OLD))
    def front(q):
        for x in (-4.3, -1.9): q.slide(x, .5, 2.1, 1.95)
        q.slide(.6, .5, 1.6, 1.95, glow=3)
        if lod < 2: q.bx(-5.6, 1.8, .36, .45, 0, .85, 'WOOD', TEAK); [q.bx(x - .06, x + .06, -.1, 2.7, .72, .84, 'WOOD', OLD) for x in (-5.5, -3.1, -.6, 1.7)]
        q.lamp(-3.1, 2.25, .5); q.bulb(1.2, 2.4, .1)
    m.on('f', 0, front); m.on('f', -1.6, lambda q: (q.slide(4.9, .35, 1.6, 1.9, col=OLD, glow=3), q.floats(6.1, 2.0, .12, 4))); m.on('r', 6.4, lambda q: (q.win(3.6, 1.7, 1.1, .8, fr=BRONZE), q.gas(5.4))); m.on('l', -5.6, lambda q: (q.win(-2.4, 1.8, 1.5, 1.0, fr=BRONZE), q.win(-5.6, 1.8, 1.1, 1.0, fr=BRONZE), q.ac(-4.1))); m.on('b', -7.6, lambda q: (q.win(3.8, 1.8, 1.5, 1.0, fr=BRONZE), q.win(.5, 1.8, 1.1, 1.0, fr=BRONZE)))
    if lod < 2: m.cyl((2.6, -.3, -2.2), (2.6, .75, -2.2), .62, .60, 12 if lod == 0 else 6, 'STONE', CORAL, 3); m.cyl((2.6, .75, -2.2), (2.6, .757, -2.2), .45, .45, 12 if lod == 0 else 6, 'METAL', (.02, .02, .02)); shisa(m, -1.9, 3.6 - .45, -.05) if lod == 0 else None
    if lod == 0: [m.pole(x, -2.2, -.2, 2.2, .06) for x in (1.95, 3.15)]; m.bx(1.8, 3.3, 2.15, 2.25, -2.26, -2.14, 'WOOD', OLD); m.cyl((2.6, 2.15, -2.2), (2.6, 1.0, -2.2), .012, .012, 3, 'WOOD', PALE); m.cyl((2.6, .8, -2.2), (2.6, 1.05, -2.2), .11, .14, 8, 'WOOD', PALE); [A.pot(m, -5.2 + k * .55, 1.15, m.r.uniform(.9, 1.4), m.r) for k in range(3)]
    return m
def breeze(q, x0, x1, y0, y1, z=0, col=(.80, .79, .74), st=.39): # wall of patterned breeze blocks
    q.poly([(x0, y0, z - .12), (x1, y0, z - .12), (x1, y1, z - .12), (x0, y1, z - .12)], 'METAL', (.07, .07, .065))
    if q.lod == 2: return
    nx, ny = max(1, round((x1 - x0) / st)), max(1, round((y1 - y0) / st)); sx, sy = (x1 - x0) / nx, (y1 - y0) / ny
    if q.lod:
        for k in range(ny + 1): q.bx(x0, x1, y0 + k * sy - .07, y0 + k * sy + .07, z - .1, z + .02, 'CONCRETE', col, 0, 'blrud')
        for k in range(nx + 1): q.bx(x0 + k * sx - .06, x0 + k * sx + .06, y0, y1, z - .1, z + .025, 'CONCRETE', col, 0, 'blrud')
        return
    for k in range(ny + 1): q.bx(x0, x1, y0 + k * sy - .035, y0 + k * sy + .035, z - .12, z + .02, 'CONCRETE', col, 0, 'b')
    for k in range(nx + 1): q.bx(x0 + k * sx - .035, x0 + k * sx + .035, y0, y1, z - .12, z + .017, 'CONCRETE', col, 0, 'bud')
    for i in range(nx):
        for j in range(ny): x, y = x0 + (i + .5) * sx, y0 + (j + .5) * sy; q.poly([(x, y - sy * .36, z), (x + sx * .36, y, z), (x, y + sy * .36, z), (x - sx * .36, y, z)], 'CONCRETE', col)
def oki3(lod): # typhoon-proof concrete house: flat roofs, breeze-block screens, outside stairs, water tank
    m = B(lod, 31, 4); C = (.97, .97, .94); W = 4.6; m.base(-W, W, -9, 0, .3); m.mass(-W, W, -9, -1.5, .3, 3.2, 3, C); m.mass(-W, 1.6, -9, -2.9, 3.2, 6.2, 3, C)
    for x0, x1, z0, z1, y in ((-W - .35, W + .35, -9.3, .0, 3.2), (-W - .35, 2.0, -9.3, -1.7, 6.2)): m.bx(x0, x1, y, y + .22, z0, z1, 'CONCRETE', (.66, .65, .61), 0, 'db' if lod == 2 else '')
    def front(q):
        q.win(-2.6, 1.55, 2.6, 2.0); q.door(.4, .3, (.12, .25, .30)); q.win(3.2, 1.75, 1.6, 1.2, shut=True); q.step(-.4, 1.2, 0, .35, 1, 1.0)
    m.on('f', -1.5, front); m.on('f', -2.9, lambda q: (q.win(-2.9, 4.75, 2.2, 1.9), q.win(-.2, 5.0, 1.5, 1.2, shut=True), q.bulb(-1.4, 5.7, .06)))
    m.on('f', 0, lambda q: (breeze(q, 2.0, W, .3, 3.0, -.05), [q.bx(x - .13, x + .13, -.3, 3.2, -.25, 0, 'CONCRETE', (.62, .61, .57)) for x in (-W + .1, 1.75, W - .1)] if lod < 2 else None))
    if lod < 2:
        m.rail([(-W - .25, -2.6), (-W - .25, -.1), (W + .25, -.1), (W + .25, -8.9), (2.6, -8.9)], .95, 3.42, 'METAL', (.72, .73, .70), .15); m.stairs(W + .05, W + .95, -.6, 0, -5.4, 3.35, col=(.60, .59, .55)); m.wash(2.4, 4.4, 5.0, -4.6)
        if lod == 0: [m.pole(x, -4.6, 3.4, 5.05, .025, 'GALV') for x in (2.4, 4.4)]
    m.cyl((-2.6, 6.42, -7.2), (-2.6, 8.0, -7.2), .75, .75, 14 if lod == 0 else 7 if lod == 1 else 4, 'METAL', (.72, .73, .72), caps=False); m.cyl((-2.6, 8.0, -7.2), (-2.6, 8.22, -7.2), .75, .2, 14 if lod == 0 else 7 if lod == 1 else 4, 'METAL', (.72, .73, .72), caps=False)
    if lod == 0: [m.bx(-2.6 + a - .05, -2.6 + a + .05, 6.4, 6.46, -7.9, -6.5, 'METAL', DARK) for a in (-.4, .4)]; m.pipe(-4.9, .2, 6.2, -8.6); shisa(m, 1.6, 3.42, -.25)
    m.on('r', 1.6, lambda q: q.win(5.6, 4.9, 1.1, 1.2)); m.on('l', -W, lambda q: (q.win(-4.2, 4.9, 1.5, 1.1), q.win(-7.2, 4.9, 1.1, 1.1), q.win(-3.4, 1.8, 1.5, 1.1), q.win(-7.0, 1.8, 1.1, 1.1), q.ac(-5.3), q.ac(-5.7, 3.5))); m.on('b', -9, lambda q: (q.win(2, 4.9, 1.5, 1.1), q.win(2, 1.8, 1.5, 1.1), q.win(-2.6, 1.8, 1.1, 1.1), q.gas(-.8))); return m

# ============================================================ boat houses and stilts (y = 0 is the water)
def boat(m, L, Bm, dr, free, rise, n=9, col=WHITE, bot=(.30, .07, .05), band=(.05, .16, .34), deck=(.30, .42, .44), stern=.82, rake=.7, bul=.35, inner=WHITE, off=(0, 0, 0), rot=0, full=2.3, mat='METAL', wood=False):
    """Hull lofted from stern (-z) to bow (+z); y = 0 is the water line. Returns the deck height amidships."""
    q = M(); N = n; S = []
    def st(t):
        w = Bm / 2 * (stern + (1 - stern) * math.sin(min(1, t / .38) * PI / 2)) if t < .5 else Bm / 2 * max(.012, 1 - ((t - .5) / .5) ** full); k = -dr * (1 - max(0, (t - .72) / .28) ** 2 * .85); top = free + rise * max(0, (t - .35) / .65) ** 2 + rise * .12 * max(0, .3 - t) / .3; z = L * (t - .5)
        P = []
        for a, y in ((.02, k), (.62, k * .62), (.86, .06), (.965, top - max(.16, free * .30)), (1, top)):
            fl = 1 - .45 * max(0, (t - .55) / .45) * (1 - max(0, y - k) / (top - k)); P.append((w * a * fl, y, z + rake * max(0, (t - .5) * 2) ** 3 * (y - k) / (top - k)))
        return P, top, w
    for i in range(N + 1): S.append(st((i / N) ** .86 if i < N else 1))
    cs = [bot, bot, col, band]
    for i in range(N):
        a, b = S[i][0], S[i + 1][0]
        for j in range(4):
            for sg in (1, -1): f = [(sg * a[j][0], *a[j][1:]), (sg * a[j + 1][0], *a[j + 1][1:]), (sg * b[j + 1][0], *b[j + 1][1:]), (sg * b[j][0], *b[j][1:])]; q.poly(f[::-1] if sg > 0 else f, mat, cs[j], 0, None, True)
        ta, tb = S[i][1], S[i + 1][1]; wa, wb = max(.0, a[4][0] - .07), max(.0, b[4][0] - .07); da, db = ta - bul, tb - bul; za, zb = a[4][2], b[4][2] - (.07 if i == N - 1 else 0)
        q.poly([(-wa, da, za), (wa, da, za), (wb, db, zb), (-wb, db, zb)] if wb > .002 else [(-wa, da, za), (wa, da, za), (0, db, zb)], 'WOOD' if wood else 'METAL', deck)
        for sg in (1, -1):
            f = [(sg * wa, da, za), (sg * wa, ta, za), (sg * wb, tb, zb), (sg * wb, db, zb)]; q.poly(f if sg > 0 else f[::-1], mat, inner); f = [(sg * wa, ta + .002, za), (sg * a[4][0], ta + .002, a[4][2]), (sg * b[4][0], tb + .002, b[4][2]), (sg * wb, tb + .002, zb)]; q.poly(f if sg < 0 else f[::-1], mat, inner if not wood else col)
    a, t0, _ = S[0]; q.poly([(p[0], p[1], p[2]) for p in a] + [(-p[0], p[1], p[2]) for p in a[::-1]] if 0 else [(-p[0], p[1], p[2]) for p in a] + [(p[0], p[1], p[2]) for p in a[::-1]], mat, col); w = a[4][0]; z = a[4][2]; q.poly([(w - .07, t0 - bul, z + .06), (-w + .07, t0 - bul, z + .06), (-w + .07, t0, z + .06), (w - .07, t0, z + .06)][::1], mat, inner); q.poly([(-w, t0, z), (-w, t0, z + .06), (w, t0, z + .06), (w, t0, z)], mat, inner)
    m.add(q, off, rot); return free - bul
def skiff(m, x, y, z, rot=0, L=5.2, col=WHITE, band=(.05, .16, .34), wood=False): # small open boat
    n = {0: 7, 1: 4, 2: 3}[m.lod]; q = B(m.lod); boat(q, L, 1.55, .22, .48, .38, n, col, bot=(.10, .26, .30) if not wood else col, band=band, deck=(.42, .50, .50) if not wood else col, rake=.45, bul=.36, inner=col, wood=wood, mat='WOOD' if wood else 'METAL')
    if m.lod == 0:
        for a in (-.9, .55): q.bx(-.72, .72, .36, .41, a - .13, a + .13, 'WOOD', PALE)
    m.add(q, (x, y, z), rot)
def outboard(m, x, y, z, rot=0):
    q = M(); q.box((0, .42, -.12), (.15, .22, .22), 'METAL', (.05, .05, .055)); q.box((0, .50, -.12), (.155, .035, .225), 'METAL', (.7, .7, .7)); q.box((0, -.05, -.14), (.05, .32, .08), 'METAL', (.06, .06, .065)); q.box((0, .12, .02), (.10, .12, .06), 'METAL', (.3, .3, .3)); m.add(q, (x, y, z), rot)
def funaya(lod, seed, bays, tiles, board, upcol, D=10.5): # boat house: the sea runs in under the living floor
    m = B(lod, seed, 8); W = 2.45 * bays + .1; low = -4; fl = 2.45; top = 5.2
    if lod < 2: # stone foundations at the sides and back, posts in front
        for x in (-W + .25, W - .25): m.bx(x - .28, x + .28, low, .55, -D, .05, 'STONE', (.46, .45, .42), 3)
        m.bx(-W, W, low, .75, -D, -D + 1.6, 'STONE', (.46, .45, .42), 3)
        m.poly([(-W + .5, -1.4, .5), (W - .5, -1.4, .5), (W - .5, .75, -D + 1.6), (-W + .5, .75, -D + 1.6)], 'CONCRETE', (.33, .34, .30)) # slip rising from the sea bed
        for x in [-W + .14 + (2 * W - .28) * k / bays for k in range(bays + 1)]:
            m.bx(x - .12, x + .12, low if 0 < abs(x) < W - .2 else .5, fl, -.24, 0, 'WOOD', OLD)
            if lod == 0: m.bx(x - .10, x + .10, .5, fl, -4.2, -4.0, 'WOOD', OLD) if abs(x) > W - .2 else None
        m.bx(-W, W, fl - .28, fl, -.30, .04, 'WOOD', OLD); m.poly([(-W, fl - .02, -D), (W, fl - .02, -D), (W, fl - .02, -.02), (-W, fl - .02, -.02)], 'WOOD', (.16, .13, .11)); m.poly([(-W + .12, .6, -D + 1.62), (W - .12, .6, -D + 1.62), (W - .12, fl, -D + 1.62), (-W + .12, fl, -D + 1.62)], 'SIDING', TAR, 2)
        for X, o in ((-W, 1), (W, -1)): # inner side of the board walls
            m.poly([(X + o * .10, .5, -.2), (X + o * .10, .5, -D), (X + o * .10, fl, -D), (X + o * .10, fl, -.2)][::o * -1], 'SIDING', board, 2)
        if lod == 0: [m.bx(-W, W, fl - .24, fl - .03, z - .07, z + .07, 'WOOD', OLD) for z in (-2.2, -4.4, -6.6)]
    else: m.poly([(-W, low, -.6), (W, low, -.6), (W, fl, -.6), (-W, fl, -.6)], 'METAL', (.015, .016, .018))
    for sd, X in (('r', W), ('l', -W), ('b', -D)):
        a, b = {'r': (0, D), 'l': (-D, 0), 'b': (-W, W)}[sd]; m.on(sd, X, lambda q: (q.poly([(a, .5 if lod < 2 else low, 0), (b, .5 if lod < 2 else low, 0), (b, fl, 0), (a, fl, 0)], 'SIDING', board, 2, [(a, 0), (b, 0), (b, fl), (a, fl)]), q.poly([(a, fl, 0), (b, fl, 0), (b, top, 0), (a, top, 0)], 'SIDING', board if sd != 'b' else upcol, 2 if sd != 'b' or upcol == board else 3, [(a, fl), (b, fl), (b, top), (a, top)])))
    m.poly([(-W, fl, 0), (W, fl, 0), (W, top, 0), (-W, top, 0)], 'SIDING', upcol, 2 if upcol == board else 3, [(-W, fl), (W, fl), (W, top), (-W, top)]); yt = m.roof(-W, W, -D, 0, top, 1.0 + .75 * bays, .6, tiles, axis='z', wall=(2, board), verge=.6)
    def front(q):
        for k in range(bays):
            x = -W + (2 * W) * (k + .5) / bays; q.win(x, 3.95, 1.9 if bays == 1 else 1.75, 1.35, fr=BRONZE)
            if lod == 0: q.lamp(x + W / bays - .5, 2.0, -.35, glow=18)
        if lod < 2: q.bx(-W - .05, W + .05, 3.0, 3.08, .0, .55, 'WOOD', OLD); q.rail([(-W, .02), (-W, .52), (W, .52), (W, .02)], .62, 3.08, 'WOOD', OLD, .15, .02); q.bx(-W - .01, W + .01, top - .16, top + .02, 0, .05, 'WOOD', SLAT); q.shed(-W - .1, W + .1, .55, 5.12, 4.9, tiles, ends=False)
        q.wash(-W + .3, W - .3, 4.6, .38)
    m.on('f', 0, front)
    for sd, x, g in (('r', W, 1), ('l', -W, -1)): m.on(sd, x, lambda q: (q.win(g * 3, 4.0, 1.1, 1.0, fr=BRONZE), q.win(g * 7.5, 4.0, 1.1, 1.0, fr=BRONZE), q.pipe(g * (D - .3), .6, 5.1), q.floats(g * 1.0, 2.3, .1, 5), q.ac(g * 5.2, 2.7) if g > 0 else None))
    m.on('b', -D, lambda q: (q.win(W * .4, 4.0, 1.1, 1.0, fr=BRONZE), q.slide(-W * .4, .78, 1.7, 1.9), q.bulb(-W * .4, 2.85, .1), q.shed(-W, W, .9, 3.05, 2.8, tiles, ends=False) if lod < 2 else None))
    for k in range(bays if lod < 2 else 0):
        x = -W + (2 * W) * (k + .5) / bays; skiff(m, x + .1, -.02 + (.0 if k == 0 else 0), -2.4 - k * .7, .03 * (1 - 2 * k), 5.6, [WHITE, (.80, .82, .78)][k & 1], [(.05, .16, .34), (.45, .07, .05), (.04, .30, .30)][(seed + k) % 3])
        if lod == 0: outboard(m, x + .1, .2, -5.2 - k * .7)
    return m
def stilt(lod): # house on posts over the lagoon, thatched, with a deck around it and a ladder into the water
    m = B(lod, 44, 8); y = 1.6; W = 3.4; z1, z0 = -2.0, -7.6
    if lod < 2:
        m.bx(-4.6, 4.6, y - .12, y, -8.6, 0, 'WOOD', (.44, .34, .25)); m.bx(-4.62, 4.62, y - .34, y - .12, -.22, -.06, 'WOOD', OLD); m.bx(-4.62, 4.62, y - .34, y - .12, -8.5, -8.35, 'WOOD', OLD); m.bx(-4.55, -4.4, y - .34, y - .12, -8.5, -.1, 'WOOD', OLD); m.bx(4.4, 4.55, y - .34, y - .12, -8.5, -.1, 'WOOD', OLD)
        for x in (-4.3, -1.45, 1.45, 4.3):
            for z in (-.3, -3.0, -5.7, -8.3): m.pole(x, z, -4, y - .1, .11, 'WOOD', (.30, .26, .22), 8)
        for a, b in (((-4.3, .1, -.3), (-1.45, 1.3, -.3)), ((4.3, .1, -.3), (1.45, 1.3, -.3)), ((-4.3, .1, -8.3), (-1.45, 1.3, -8.3)), ((4.3, .1, -8.3), (1.45, 1.3, -8.3))): m.cyl(a, b, .05, .05, 5 if lod == 0 else 3, 'WOOD', OLD, caps=False)
        m.rail([(-1.0, -.12), (-4.48, -.12), (-4.48, -8.5), (4.48, -8.5), (4.48, -.12), (1.0, -.12)], .95, y, 'WOOD', PALE, 0, .035, posts=1.7)
        for x in (-.95, .95): m.cyl((x * .4, -2.2, .55), (x * .4, y + .9, .02), .04, .04, 5 if lod == 0 else 3, 'WOOD', PALE)
        if lod == 0: [m.cyl((-.38, -1.2 + k * .35, .43 - k * .053), (.38, -1.2 + k * .35, .43 - k * .053), .025, .025, 5, 'WOOD', PALE) for k in range(9)]
    else:
        m.bx(-4.6, 4.6, y - .3, y, -8.6, 0, 'WOOD', (.44, .34, .25), 0, 'b'); [m.poly([(x - .3, -4, -.1), (x + .3, -4, -.1), (x + .3, y - .2, -.1), (x - .3, y - .2, -.1)], 'WOOD', (.2, .17, .15)) for x in (-4.2, 0, 4.2)]
    m.mass(-W, W, z0, z1, y, y + 2.5, 2, (.42, .31, .22)); thatch(m, -W, W, z0, z1, y + 2.5, 2.7, 1.1)
    def front(q):
        q.slide(0, y + .05, 1.9, 2.0, col=TEAK); q.win(-2.2, y + 1.35, 1.4, 1.3, fr=TEAK); q.win(2.2, y + 1.35, 1.4, 1.3, fr=TEAK); q.lamp(-1.2, y + 1.9, .5); q.lamp(1.2, y + 1.9, .5)
        if lod == 0: q.surf(3.1, y, .22, 2.4, col=(.85, .80, .6), lean=.05)
    m.on('f', z1, front); m.on('r', W, lambda q: (q.win(4.8, y + 1.35, 1.7, 1.2, fr=TEAK),)); m.on('l', -W, lambda q: (q.win(-4.8, y + 1.35, 1.7, 1.2, fr=TEAK),)); m.on('b', z0, lambda q: (q.win(1.5, y + 1.35, 1.4, 1.2, fr=TEAK), q.win(-1.5, y + 1.35, 1.4, 1.2, fr=TEAK)))
    if lod == 0: m.table(-3.0, -1.05, y); m.rope(3.6, y, -.8)
    return m
def thatch(m, x0, x1, z0, z1, y, rise, over=.9, col=(.62, .50, .33), ridge=.8): # thick straw hip roof with a shaggy hem
    xc, zc = (x0 + x1) / 2, (z0 + z1) / 2; X0, X1, Z0, Z1 = x0 - over, x1 + over, z0 - over, z1 + over; ye = y - over * .62; yt = y + rise; R = (Z1 - Z0) / 2; k = max(ridge, (X1 - X0) / 2 - R * .95); th = .30
    n = 3 if m.lod == 0 else 1; ring = lambda t: (X0 + (xc - k - X0) * t, X1 + (xc + k - X1) * t, Z0 + (zc - .06 - Z0) * t, Z1 + (zc + .06 - Z1) * t, ye + (yt - ye) * (t if n == 1 else t ** .92))
    for i in range(n):
        a, b = ring(i / n), ring((i + 1) / n); C = lambda q, d=0: [(q[0] - d, q[4], q[3] + d), (q[1] + d, q[4], q[3] + d), (q[1] + d, q[4], q[2] - d), (q[0] - d, q[4], q[2] - d)]; lap = .07 if i else 0; A0, B0 = C(a, lap), C(b)
        for j in range(4): e = (j + 1) % 4; L = math.dist(A0[j], A0[e]); h = math.dist(a, b); m.poly([A0[j], A0[e], B0[e], B0[j]], 'THATCH', col, 0, [(0, i * 2), (L, i * 2), (L * .8, i * 2 + 2), (L * .2, i * 2 + 2)])
        if i: K = C(a, -.02); [m.poly([K[j], K[(j + 1) % 4], A0[(j + 1) % 4], A0[j]], 'THATCH', tuple(c * .6 for c in col)) for j in range(4)]
    q = ring(0); lo = [(q[0] + .12, ye - th, q[3] - .12), (q[1] - .12, ye - th, q[3] - .12), (q[1] - .12, ye - th, q[2] + .12), (q[0] + .12, ye - th, q[2] + .12)]; up = [(q[0], ye, q[3]), (q[1], ye, q[3]), (q[1], ye, q[2]), (q[0], ye, q[2])]
    for j in range(4): e = (j + 1) % 4; m.poly([lo[j], lo[e], up[e], up[j]], 'THATCH', tuple(c * .8 for c in col))
    m.poly(lo[::-1], 'THATCH', tuple(c * .45 for c in col))
    if m.lod < 2: m.cyl((xc - k - .15, yt, zc), (xc + k + .15, yt, zc), .19, .19, 7 if m.lod == 0 else 4, 'THATCH', tuple(c * .75 for c in col))
    if m.lod == 0: # straws hanging over the edge
        for j in range(4):
            a, b = V(*up[j]), V(*up[(j + 1) % 4]); d = (b - a).normalized(); o = V(d.z, 0, -d.x) * -1; n = int((b - a).length / .16)
            for i in range(n): p = a + (b - a) * ((i + m.r.random()) / n); h = m.r.uniform(.22, .5); w = m.r.uniform(.05, .10); f = m.r.uniform(.6, 1.05); O = o * -.03; m.two([p - d * w + O - V(0, h, 0), p + d * w * .4 + O - V(0, h * .9, 0), p + d * w + O, p - d * w + O], 'THATCH', tuple(c * f for c in col))

# ============================================================ villas
def villa1(lod): # terraced sea villa: arches below, roof deck with pergola above, outside stairs, blue shutters
    m = B(lod, 51, 5); C = (1.0, .97, .92); W = 5.2; m.base(-W, W, -9, 0, .3); m.mass(-W, W, -9, -2.6, .3, 3.4, 3, C); m.mass(-W, .8, -9, -3.6, 3.4, 6.5, 3, C)
    def arcade(q): # three round arches carry the terrace
        n = 3; w = 2 * W / n; r = 1.15; k = 10 if lod == 0 else 4
        for i in range(n):
            x = -W + (i + .5) * w; top = 3.1; ys = 1.65
            for sg in (-1, 1): q.poly([(x + (sg * w / 2 if sg < 0 else r), .0 if lod == 2 else -.3, 0), (x + (-r if sg < 0 else w / 2), .0 if lod == 2 else -.3, 0), (x + (-r if sg < 0 else w / 2), top, 0), (x + (sg * w / 2 if sg < 0 else r), top, 0)], 'SIDING', C, 3)
            P = [(x - r * math.cos(PI * j / k), ys + r * math.sin(PI * j / k)) for j in range(k + 1)]
            if lod == 2: q.poly([(x - r, ys + .8, 0), (x + r, ys + .8, 0), (x + r, top, 0), (x - r, top, 0)], 'SIDING', C, 3); continue
            for (a, b), (c, d) in zip(P, P[1:]): q.poly([(a, b, 0), (c, d, 0), (c, top, 0), (a, top, 0)], 'SIDING', C, 3, [(a, b), (c, d), (c, top), (a, top)]); q.poly([(a, b, 0), (a, b, -.35), (c, d, -.35), (c, d, 0)], 'SIDING', C, 3, None)
            for sg in (-1, 1): p = [(x + sg * r, -.3, 0), (x + sg * r, -.3, -.35), (x + sg * r, ys, -.35), (x + sg * r, ys, 0)]; q.poly(p[::-1] if sg > 0 else p, 'SIDING', C, 3)
    m.on('f', 0, arcade); [m.on(sd, X, lambda q: q.poly([(a, -.3, 0), (b, -.3, 0), (b, 3.1, 0), (a, 3.1, 0)], 'SIDING', C, 3)) for sd, X, a, b in (('r', W, 0, 2.6), ('l', -W, -2.6, 0))]
    m.bx(-W - .12, W + .12, 3.1, 3.4, -2.6, .12, 'SIDING', C, 3, 'dbu' if lod == 2 else ''); m.poly([(-W, .32, -2.6), (-W, .32, 0), (W, .32, 0), (W, .32, -2.6)], 'ROCK' if 0 else 'STONE', (.72, .55, .42), 2) if lod < 2 else None
    m.poly([(-W, 3.415, 0), (W, 3.415, 0), (W, 3.415, -2.6), (-W, 3.415, -2.6)], 'STONE', (.70, .52, .40), 2); m.flat(.8, W, -9, -2.6, 3.41, 'STONE', (.70, .52, .40), 2); m.flat(-W, .8, -9, -3.6, 6.5, 'STONE', (.70, .52, .40), 2)
    if lod < 2: # parapets
        for a, b, c, d, y in ((-W, W, -.13, .05, 3.4), (-W, -W + .18, -3.6, -.13, 3.4), (W - .18, W, -9, -.13, 3.4), (.8, W - .18, -9, -8.82, 3.4), (-W, .8, -3.78, -3.6, 6.5), (-W, -W + .18, -9, -3.78, 6.5), (.62, .8, -9, -3.78, 6.5), (-W + .18, .62, -9, -8.82, 6.5)): m.bx(a, b, y, y + .75, c, d, 'SIDING', C, 3, 'd'); m.bx(a - .03, b + .03, y + .75, y + .81, c - .03, d + .03, 'STONE', (.72, .50, .38), 1)
    B2 = (.10, .27, .42)
    def shut(q, x, y, w, h, z=0):
        q.win(x, y, w, h, z, (.80, .80, .76)); [q.bx(x + sg * (w / 2 + .32) - .25, x + sg * (w / 2 + .32) + .25, y - h / 2 - .04, y + h / 2 + .04, z + .01, z + .06, 'WOOD', B2) for sg in (-1, 1)] if lod < 2 else None
        if lod == 0: [q.bx(x + sg * (w / 2 + .32) - .21, x + sg * (w / 2 + .32) + .21, y - h / 2 + .06 + k * .14, y - h / 2 + .09 + k * .14, z + .06, z + .08, 'WOOD', B2, 0, 'bud') for sg in (-1, 1) for k in range(int(h / .14))]
    m.on('f', -2.6, lambda q: (q.win(-3.2, 1.55, 1.8, 2.1, fr=(.80, .80, .76)), q.door(0, .3, B2), q.win(3.2, 1.55, 1.8, 2.1, fr=(.80, .80, .76)), q.lamp(1.4, 2.4, .3))); m.on('f', -3.6, lambda q: (shut(q, -3.4, 4.7, 1.5, 1.9), shut(q, -.8, 4.7, 1.1, 1.9)))
    for x in (1.6, 4.7): [m.pole(x, z, 3.4, 6.0, .08, 'WOOD', PALE) for z in (-4.0, -7.6)] if lod < 2 else None
    if lod < 2: [m.bx(x - .05, x + .05, 6.0, 6.18, -8.2, -3.4, 'WOOD', PALE) for x in (1.6, 4.7)]; [m.bx(1.1, 5.2, 6.18, 6.27, -8.0 + k * .55, -7.93 + k * .55, 'WOOD', PALE) for k in range(9)]
    if lod == 0: m.table(3.1, -5.6, 3.42, chairs=4); m.shade(-3.3, -1.3, 3.42, col=(.86, .84, .76), alt=(.20, .42, .55)); [m.box((-1.8 + k * 1.0, 3.62, -1.4), (.3, .05, .85), 'WOOD', TEAK) for k in range(2)]; [m.box((-1.8 + k, 3.70, -1.35), (.27, .04, .8), 'SIDING', (.8, .8, .76), 6) for k in range(2)]; [A.pot(m, x, .35, 1.5, m.r) for x in (-1.75, 1.75)]
    m.on('r', .8, lambda q: q.door(6.6, 3.4, B2) if lod < 2 else None); m.on('r', W, lambda q: (shut(q, 4.6, 1.8, 1.1, 1.2), shut(q, 7.4, 1.8, 1.1, 1.2))); m.on('l', -W, lambda q: (shut(q, -5.4, 4.9, 1.1, 1.2), shut(q, -7.8, 4.9, 1.1, 1.2), shut(q, -5.2, 1.8, 1.1, 1.2), q.ac(-7.4))); m.on('b', -9, lambda q: (shut(q, 3.4, 4.9, 1.1, 1.2), shut(q, -2.8, 1.8, 1.1, 1.2), shut(q, 2.8, 1.8, 1.1, 1.2)))
    return m
def villa2(lod): # painted timber villa with a glazed blue hip roof and a balcony that runs around the upper floor
    m = B(lod, 54, 10); W, D = 4.6, 9.4; z1 = -1.5; m.base(-W, W, -D, z1, .55, 'STONE', (.62, .58, .52), 3); m.mass(-W, W, -D, z1, .55, 6.2, 0, (1, .99, .96)); yt = m.roof(-W, W, -D, z1, 6.2, 2.0, 1.55, SEA, style='hip', ends=False); T = (.84, .83, .79)
    if lod < 2:
        m.bx(-W - 1.4, W + 1.4, 3.22, 3.38, z1, z1 + 1.45, 'WOOD', PALE); [m.bx(a, b, 3.22, 3.38, -D, z1, 'WOOD', PALE) for a, b in ((-W - 1.4, -W), (W, W + 1.4))]
        m.bx(-W - 1.4, W + 1.4, .38, .52, z1, z1 + 1.45, 'WOOD', PALE); m.bx(-W - 1.35, W + 1.35, -2.5, .38, z1, z1 + 1.35, 'STONE', (.62, .58, .52), 3, 'd')
        P = [(-W - 1.3, z) for z in (-9.2, -5.2)] + [(x, -.15) for x in (-W - 1.3, -2.9, -1.0, 1.0, 2.9, W + 1.3)] + [(W + 1.3, z) for z in (-9.2, -5.2)]; [m.bx(x - .07, x + .07, (.52 if z > -1 else -.5), 5.42, z - .07, z + .07, 'WOOD', T) for x, z in P]
        m.rail([(-W - 1.3, -D), (-W - 1.3, -.15), (W + 1.3, -.15), (W + 1.3, -D)], 1.0, 3.38, 'WOOD', T, .16, .025, posts=9); m.rail([(-W - 1.3, z1), (-W - 1.3, -.15), (-1.0, -.15)], .9, .52, 'WOOD', T, .16, .025, posts=9); m.rail([(1.0, -.15), (W + 1.3, -.15), (W + 1.3, z1)], .9, .52, 'WOOD', T, .16, .025, posts=9); m.step(-1.1, 1.1, -.05, .52, 2, .3, 'STONE', (.62, .58, .52), 1)
    else: m.bx(-W - 1.4, W + 1.4, 3.1, 3.5, -D, -.05, 'WOOD', T, 0, 'ud'); m.poly([(-W - 1.3, -2, -.1), (W + 1.3, -2, -.1), (W + 1.3, .55, -.1), (-W - 1.3, .55, -.1)], 'STONE', (.62, .58, .52), 3)
    fr = (.80, .80, .77); m.on('f', z1, lambda q: (q.door(0, .55, (.12, .34, .40)), q.win(-2.8, 1.75, 2.0, 1.9, fr=fr), q.win(2.8, 1.75, 2.0, 1.9, fr=fr), q.win(-2.9, 4.6, 1.7, 2.0, fr=fr), q.win(0, 4.6, 1.7, 2.0, fr=fr), q.win(2.9, 4.6, 1.7, 2.0, fr=fr), q.lamp(-1.0, 2.6, .5), q.lamp(1.0, 2.6, .5)))
    for sd, x, g in (('r', W, 1), ('l', -W, -1)): m.on(sd, x, lambda q: (q.win(g * 3.4, 4.6, 1.5, 1.9, fr=fr), q.win(g * 6.8, 4.6, 1.5, 1.9, fr=fr), q.win(g * 3.4, 1.8, 1.5, 1.5, fr=fr), q.win(g * 6.8, 1.8, 1.5, 1.5, fr=fr)))
    m.on('b', -D, lambda q: (q.win(2.4, 4.7, 1.5, 1.2, fr=fr), q.win(-2.4, 4.7, 1.5, 1.2, fr=fr), q.win(2.4, 1.9, 1.5, 1.2, fr=fr), q.door(-1.5, .55), q.ac(.3)))
    if lod == 0: m.table(-3.6, -.75, .52); m.table(3.4, -.75, 3.38); m.surf(W - .5, .52, z1 + .3, 2.3, col=(.80, .62, .20), band=WHITE)
    return m
def villa3(lod): # villa with a round stair tower, one-pitch roofs and a curved balcony
    m = B(lod, 57, 7); C = (1, .98, .95); m.base(-5.6, 3.2, -8.4, -.8, .3); m.mass(-5.6, 3.2, -8.4, -.8, .3, 6.2, 1, C); g = (.55, .28, .19)
    for x, o in ((-5.6, -1), (3.2, 1)): p = [(x, 6.2, -8.4), (x, 6.2, -.8), (x, 7.7, -8.4)]; m.poly(p if o < 0 else p[::-1], 'SIDING', C, 1, None)
    m.poly([(3.2, 6.2, -8.4), (-5.6, 6.2, -8.4), (-5.6, 7.7, -8.4), (3.2, 7.7, -8.4)], 'SIDING', C, 1)
    a, b = (6.2 - .14, -.1), (7.7 + .08, -8.8); L = 9; m.poly([(-6.1, a[0], a[1]), (3.7, a[0], a[1]), (3.7, b[0], b[1]), (-6.1, b[0], b[1])], 'KAWARA', g, 1, [(0, 0), (9.8, 0), (9.8, L), (0, L)]); m.poly([(-6.1, b[0] - .16, b[1]), (3.7, b[0] - .16, b[1]), (3.7, a[0] - .16, a[1]), (-6.1, a[0] - .16, a[1])], 'WOOD', PALE)
    if lod < 2: m.poly([(-6.1, a[0] - .16, a[1]), (3.7, a[0] - .16, a[1]), (3.7, a[0], a[1]), (-6.1, a[0], a[1])], 'WOOD', (.80, .78, .74)); [m.poly([(x, a[0] - .16, a[1]), (x, b[0] - .16, b[1]), (x, b[0], b[1]), (x, a[0], a[1])][::o], 'WOOD', (.80, .78, .74)) for x, o in ((3.7, 1), (-6.1, -1))]; m.poly([(3.7, b[0] - .16, b[1]), (-6.1, b[0] - .16, b[1]), (-6.1, b[0], b[1]), (3.7, b[0], b[1])], 'WOOD', (.80, .78, .74))
    n = {0: 20, 1: 9, 2: 5}[lod]; c = (3.6, -2.7); R = 1.75; m.cyl((c[0], -2.5, c[1]), (c[0], 8.1, c[1]), R, R, n, 'SIDING', (.96, .84, .74), 6, caps=False); m.cyl((c[0], 8.1, c[1]), (c[0], 9.5, c[1]), R + .35, .04, n, 'KAWARA', g, caps=False); m.cyl((c[0], 8.02, c[1]), (c[0], 8.1, c[1]), R + .35, R + .35, n, 'WOOD', (.80, .78, .74)) if lod < 2 else None
    if lod < 2:
        for k, y in enumerate((1.9, 3.4, 4.9, 6.4)): an = .25 + k * .5; m.add(_pane(lod, .55, 1.0, 60 + k), (c[0] + math.sin(an) * (R - .015), y, c[1] + math.cos(an) * (R - .015)), an)
        k = 12 if lod == 0 else 5; P = [(-1.6 + 2.7 * math.cos(PI - PI * i / k), -.8 + 1.7 * math.sin(PI * i / k)) for i in range(k + 1)]; m.poly([(x, 3.42, z) for x, z in P], 'STONE', (.70, .55, .44), 2); m.poly([(x, 3.2, z) for x, z in P[::-1]], 'CONCRETE', (.7, .69, .66)); [m.poly([(p[0], 3.2, p[1]), (q[0], 3.2, q[1]), (q[0], 3.42, q[1]), (p[0], 3.42, p[1])], 'SIDING', C, 1) for p, q in zip(P, P[1:])]
        m.rail(P, .98, 3.42, 'METAL', (.10, .12, .13), .15, .016, posts=1); [m.cyl((x, -.3, .35), (x, 3.2, .35), .13, .11, 10 if lod == 0 else 5, 'SIDING', C, 1, caps=False) for x in (-3.0, -.2)]
    F = (.12, .13, .14); m.on('f', -.8, lambda q: (q.win(-3.0, 4.6, 1.9, 2.2, fr=F), q.win(-.3, 4.6, 1.9, 2.2, fr=F), q.win(-3.0, 1.6, 1.9, 2.2, fr=F), q.door(-.2, .3, (.40, .25, .15)), q.step(-1.2, .8, 0, .3, 1, .9), q.win(-5.0, 4.8, .6, 1.5, fr=F), q.win(-5.0, 1.8, .6, 1.5, fr=F), q.win(1.45, 4.8, .7, 1.5, fr=F), q.win(1.45, 1.8, .7, 1.5, fr=F))); m.on('l', -5.6, lambda q: (q.win(-3.2, 4.8, 1.7, 1.2, fr=F), q.win(-6.6, 4.8, 1.1, 1.2, fr=F), q.win(-3.2, 1.8, 1.7, 1.2, fr=F), q.ac(-6.4))); m.on('r', 3.2, lambda q: (q.win(6.4, 4.8, 1.5, 1.2, fr=F), q.win(6.4, 1.8, 1.5, 1.2, fr=F), q.gas(7.4))); m.on('b', -8.4, lambda q: (q.win(3.4, 4.8, 1.7, 1.2, fr=F), q.win(-.6, 4.8, 1.7, 1.2, fr=F), q.win(3.4, 1.8, 1.1, 1.2, fr=F), q.door(0, .3)))
    if lod == 0: m.table(-1.6, .0, 3.44); [A.pot(m, x, -.35, 1.5, m.r) for x in (-1.25, -4.2)]
    return m
def _pane(lod, w, h, seed): q = B(lod, seed); q.win(0, 0, w, h, fr=(.12, .13, .14)); return q
def modern(lod): # white modern beach house: floating upper box, glass living room, timber screen, pool on the deck
    m = B(lod, 61, 3); C = (.92, .92, .90); F = (.05, .055, .06); m.bx(-7.2, 7.2, -2.5, .35, -13, 0, 'CONCRETE', (.66, .65, .62), 0, 'dub' if lod == 2 else 'du'); D = 'WOOD', (.46, .37, .29) # deck around the pool
    px0, px1, pz0, pz1 = -6.4, 1.6, -4.4, -1.4
    for a, b, c, d in ((-7.2, 7.2, pz1, 0), (-7.2, px0, pz0, pz1), (px1, 7.2, pz0, pz1), (-7.2, 7.2, -13, pz0)) if lod < 2 else ((-7.2, 7.2, -13, 0),): m.flat(a, b, c, d, .35, *D)
    m.flat(px0, px1, pz0, pz1, .24 if lod < 2 else .39, 'METAL', (.06, .33, .37), 14)
    if lod < 2: [m.poly(p, 'SIDING', (.35, .62, .66), 5) for p in ([(px0, .1, pz1), (px0, .1, pz0), (px0, .35, pz0), (px0, .35, pz1)][::-1], [(px1, .1, pz0), (px1, .1, pz1), (px1, .35, pz1), (px1, .35, pz0)][::-1], [(px0, .1, pz0), (px1, .1, pz0), (px1, .35, pz0), (px0, .35, pz0)])]; [m.bx(a, b, .33, .40, c, d, 'STONE', (.78, .76, .70), 2) for a, b, c, d in ((px0 - .3, px1 + .3, pz1, pz1 + .3), (px0 - .3, px1 + .3, pz0 - .3, pz0), (px0 - .3, px0, pz0, pz1), (px1, px1 + .3, pz0, pz1))]
    z1 = -6.6; m.mass(1.4, 6.4, -13, z1, .35, 3.2, 5 if 0 else 1, C); m.poly([(-5.8, .35, -13), (-5.8, .35, -12.7), (-5.8, 3.2, -12.7), (-5.8, 3.2, -13)], 'SIDING', C, 1); m.on('b', -13, lambda q: q.poly([(-1.4, .35, 0), (5.8, .35, 0), (5.8, 3.2, 0), (-1.4, 3.2, 0)], 'SIDING', C, 1))
    def glass(q, x0, x1, y0, y1, n):
        w = (x1 - x0) / n
        for k in range(n): q.win(x0 + (k + .5) * w, (y0 + y1) / 2, w - .08, y1 - y0 - .06, 0, F, sill=False)
    m.on('f', z1 - .5, lambda q: glass(q, -5.8, 1.4, .35, 3.2, 3)); m.on('l', -5.8, lambda q: glass(q, -12.9, 7.1 * -1, .35, 3.2, 2)); up = (-6.6, 4.4, -12.4, -5.2)
    m.bx(up[0], up[1], 3.2, 3.42, up[2], up[3], 'SIDING', C, 6, 'bu' if lod == 2 else ''); m.mass(up[0], up[1], up[2], up[3] - 1.3, 3.42, 6.1, 1, C); m.bx(up[0], up[1], 6.1, 6.42, up[2], up[3], 'SIDING', C, 6, 'bd' if lod == 2 else ''); [m.bx(a, b, 3.42, 6.1, up[3] - 1.3, up[3], 'SIDING', C, 6, 'udb' if lod == 2 else 'ud') for a, b in ((up[0], up[0] + .22), (up[1] - .22, up[1]))]
    def upper(q):
        glass(q, up[0] + .3, 1.4, 3.45, 6.05, 3)
        if lod == 0: [q.bx(1.6 + k * .13, 1.6 + k * .13 + .05, 3.45, 6.08, 1.14, 1.24, 'WOOD', TEAK, 0, 'ud') for k in range(20)]
        else: q.poly([(1.6, 3.45, 1.2 if lod == 1 else .05), (4.18, 3.45, 1.2 if lod == 1 else .05), (4.18, 6.08, 1.2 if lod == 1 else .05), (1.6, 6.08, 1.2 if lod == 1 else .05)], 'SIDING', TEAK, 2)
        q.bulb(-3, 6.03, .5)
    m.on('f', up[3] - 1.3, upper); m.rail([(up[0] + .22, up[3] - .08), (1.5, up[3] - .08)], 1.0, 3.42, 'METAL', STEEL, 0, .018, posts=1.9) if lod < 2 else None
    if lod == 0: [m.bx(x, x + .012, 0, 0, 0, 0, 'GLASS') for x in ()]; m.stairs(5.2, 6.6, .3, 0, -.3, .35, 'STONE', (.70, .68, .63), 1)
    m.on('f', z1, lambda q: (q.door(3.4, .35, TEAK), q.bx(4.9, 6.38, .36, 3.18, .02, .07, 'WOOD', TEAK) if lod < 2 else None, q.bulb(3.4, 2.95, .4, .3))); m.on('r', 6.4, lambda q: (q.win(8.6, 1.9, 1.9, .8, fr=F), q.win(11.4, 1.9, 1.1, .8, fr=F), q.ac(12.2))); m.on('l', up[0], lambda q: q.win(-9.6, 4.9, 2.4, .8, fr=F)); m.on('b', up[2], lambda q: (q.win(2, 4.8, 2.0, 1.0, fr=F), q.win(-2, 4.8, 2.0, 1.0, fr=F))); m.on('r', up[1], lambda q: q.win(9.4, 4.8, 1.8, 1.2, fr=F))
    m.poly([(up[0], 6.43, up[3]), (up[1], 6.43, up[3]), (up[1], 6.43, up[2]), (up[0], 6.43, up[2])], 'ROOF') if lod < 2 else None
    if lod < 2: m.flat(1.4, 6.4, -13, z1, 3.21, 'ROOF'); [m.box((x, .52, -.75), (.32, .06, .55), 'WOOD', TEAK) for x in (-5.4, -4.2, -3.0)]
    if lod == 0:
        for x in (-5.4, -4.2, -3.0): m.box((x, .60, -.72), (.29, .035, .52), 'SIDING', (.84, .84, .80), 6); q = M(); q.box((0, .22, -.02), (.29, .26, .035), 'SIDING', (.84, .84, .80), 6); m.add(q, (x, .56, -1.28))
        m.shade(-4.8, -1.0, .35, 1.3, col=(.86, .85, .80)); m.table(4.4, -2.6, .35, chairs=4); [m.box((x, .62, -.2), (.7, .27, .2), 'CONCRETE', (.7, .69, .66)) for x in (2.6, 4.3)]; [A.pot(m, x + a, -.2, 1.2, m.r) for x in () for a in ()]
        for y in (.75, 1.35): m.rail([(-7.15, -.06), (1.6, -.06)], .9, .35, 'METAL', STEEL, 0, .016) if y < 1 else None
    return m

# ============================================================ beach
def surfshop(lod): # board-clad shop with a stepped false front, deck, board rack and mural stripes
    m = B(lod, 64, 5); W, D = 4.0, 8.6; m.base(-W, W, -D, 0, .3); m.mass(-W, W, -D, 0, .3, 3.5, 0, (1, 1, .98)); m.shd = None; TQ = (.10, .42, .46)
    m.poly([(-W - .3, 3.55, 0), (W + .3, 3.55, 0), (W + .3, 3.05, -D - .4), (-W - .3, 3.05, -D - .4)], 'SIDING', (.42, .46, .47), 4); m.bx(-W, W, 3.3, 4.25, -.16, .05, 'SIDING', (1, 1, .98), 0); m.bx(-2.6, 2.6, 4.25, 5.15, -.16, .05, 'SIDING', (1, 1, .98), 0)
    def front(q):
        q.shop(-3.4, .1, .75, 2.75); q.door(1.1, .3, TQ); q.shop(2.0, 3.6, .95, 2.6, fr=(.8, .8, .78))
        if lod < 2:
            q.bx(-W - .06, W + .06, 4.22, 4.30, -.20, .10, 'WOOD', TQ); q.bx(-2.66, 2.66, 5.12, 5.20, -.20, .10, 'WOOD', TQ); q.text('SURF', 0, 4.71, .64, .07, 'METAL', (.80, .28, .08), w=.13); q.shed(-W, W, 1.5, 3.25, 2.8, (.70, .66, .55), 'SIDING', br=0); [q.pole(x, 1.4, 0, 2.75, .05, 'WOOD', PALE) for x in (-W + .1, -1.2, 1.7, W - .1)]; q.bx(-W, W, .02, .28, 0, 1.55, 'WOOD', PALE)
        if lod == 0:
            for k, c in enumerate(((.83, .80, .70), (.12, .40, .48), (.80, .62, .16), (.80, .30, .12), (.82, .84, .82))): q.surf(2.0 + k * .42, .28, .62, 2.1 + .12 * (k % 3), .24, .16, col=c, band=(.8, .8, .78) if k & 1 else (.1, .2, .35))
            q.bx(1.8, 3.9, 1.35, 1.41, .28, .34, 'WOOD', PALE); q.bulb(1.1, 2.6, .5); q.bx(-3.1, -1.5, .62, .68, .5, .95, 'WOOD', TEAK); [q.bx(x, x + .06, .28, .62, .55, .9, 'WOOD', TEAK) for x in (-3.0, -1.7)]
            [q.box((-3.3 + k * .3, 2.4, 1.3), (.13, .30, .02), 'SIDING', CLOTH[k % 6], 6) for k in range(5)]
        elif lod == 1: [q.surf(2.0 + k * .42, .28, .62, 2.2, .24, .16, col=c) for k, c in enumerate(((.83, .80, .70), (.12, .40, .48), (.80, .62, .16)))]
    m.on('f', 0, front)
    m.on('r', W, lambda q: (q.win(5.6, 1.9, 1.1, 1.0), q.ac(7.2), [q.bx(.3, 8.4, y, y + .16, .005, .02, 'METAL', c) for y, c in ((1.1, (.10, .42, .46)), (1.34, (.80, .62, .16)), (1.58, (.80, .30, .12)))] if lod < 2 else None)); m.on('l', -W, lambda q: (q.win(-3.0, 1.9, 1.5, 1.0), q.win(-6.4, 1.9, 1.1, 1.0), q.gas(-8.2))); m.on('b', -D, lambda q: q.door(1.5, .3)); return m
def bar(lod): # beach bar: thatched roof on posts over a square counter, stools, string of lamps
    m = B(lod, 67, 9); y = .25; W = 3.6; c = (0, -3.9); m.bx(-W - .5, W + .5, -1.5, y, -8.3, 0, 'WOOD', PALE, 0, 'db' if lod == 2 else 'd')
    for x in (-W, W) if lod == 2 else (-W, -1.2, 1.2, W):
        for z in (-.6,) if lod == 2 else (-.6, -7.2) if lod else (-.6, -2.8, -5.0, -7.2): m.pole(x, z, 0, 2.95, .10, 'WOOD', (.36, .27, .20)) if abs(x) > 2 or z in (-.6, -7.2) else None
    thatch(m, -W, W, -7.2, -.6, 3.1, 2.7, .85, (.60, .49, .33), .5)
    m.bx(-2.4, 2.4, y, 1.28, -2.75, -2.25, 'SIDING', (.24, .42, .44), 2, 'udb' if lod == 2 else ''); m.bx(-2.6, 2.6, 1.28, 1.36, -2.9, -1.95, 'WOOD', TEAK, 0, 'db' if lod == 2 else ''); [m.bx(a, b, y, 1.28, -5.6, -2.75, 'SIDING', (.24, .42, .44), 2) for a, b in ((-2.4, -1.95), (1.95, 2.4))] if lod < 2 else None
    m.bx(-2.4, 2.4, y, 2.9, -6.0, -5.6, 'SIDING', (.33, .25, .18), 2, 'ud' if lod == 2 else '')
    if lod < 2:
        [m.bx(a, b, 1.28, 1.36, -5.7, -2.75, 'WOOD', TEAK) for a, b in ((-2.6, -1.85), (1.85, 2.6))]; m.on('f', -5.6, lambda q: (q.board('BAR', 0, 2.55, .42, 2.2, (.60, .20, .08), (.86, .82, .70)), [q.bx(-2.2, 2.2, h, h + .04, 0, .26, 'WOOD', PALE) for h in (1.35, 1.8)]))
        m.on('f', 0, lambda q: q.board('BAR', 0, 3.42, .52, 2.0, (.13, .28, .30), (.80, .77, .66), z=.38)); [m.bx(x - .04, x + .04, 3.36, 3.44, -1.3, .38, 'WOOD', TEAK) for x in (-.8, .8)] if lod < 2 else None
    if lod == 0:
        for h in (1.39, 1.84):
            for k in range(26): x = -2.1 + k * .165; q = m.r.uniform(.10, .15); m.cyl((x, h, -5.45), (x, h + q, -5.45), .035, .035, 5, 'GLASS' if k % 3 == 0 else 'METAL', m.r.choice([(.10, .25, .10), (.45, .22, .05), (.7, .68, .6), (.35, .05, .05)])); m.cyl((x, h + q, -5.45), (x, h + q + .1, -5.45), .014, .012, 4, 'METAL', (.3, .25, .15))
        for x in (-2.0, -1.2, -.4, .4, 1.2, 2.0): m.cyl((x, y, -1.5), (x, .95, -1.5), .035, .03, 6, 'WOOD', OLD); m.cyl((x, .95, -1.5), (x, 1.01, -1.5), .19, .19, 10, 'WOOD', TEAK); m.cyl((x, y, -1.5), (x, y + .04, -1.5), .2, .2, 8, 'WOOD', OLD)
        for a, b in (((-W, -.6), (W, -.6)), ((-W, -7.2), (-W, -.6)), ((W, -.6), (W, -7.2))):
            P = [V(a[0] + (b[0] - a[0]) * t / 10, 2.72 - .28 * math.sin(PI * ((t / 5) % 1)), a[1] + (b[1] - a[1]) * t / 10) for t in range(11)]; m.tube(P, .008, 3, 'METAL', DARK); [m.ball(p - V(0, .05, 0), .042, 'EMISSIVE', (1, .72, .36) if i & 1 else (1, .45, .2), 70, 6, 4) for i, p in enumerate(P)]
        m.table(-3.0, -4.6, y); m.table(3.0, -4.9, y); m.surf(-3.62, y, -7.0, 2.3, col=(.80, .62, .20)); [m.lamp(x, 2.35, -2.4, .18, .4) for x in (-1.3, 1.3)]
    return m
def kiosk(lod): # shaved-ice stand: open hatch, striped awning, ice banner
    m = B(lod, 70, 3); W, D = 1.9, 3.2; m.base(-W, W, -D, 0, .15); m.mass(-W, W, -D, 0, .15, 2.75, 0, (1, 1, 1)); m.bx(-W - .25, W + .25, 2.75, 2.95, -D - .25, .25, 'SIDING', (.86, .86, .83), 6); m.flat(-W - .2, W + .2, -D - .2, .2, 2.96, 'ROOF') if lod < 2 else None; R1, W1 = (.72, .16, .13), (.86, .85, .81)
    def front(q):
        q.shop(-1.5, 1.0, 1.05, 2.25)
        if lod < 2:
            q.bx(-1.7, 1.2, .97, 1.05, 0, .42, 'WOOD', PALE); n = 9
            for k in range(n): q.shed(-1.75 + k * 3.5 / n, -1.75 + (k + 1) * 3.5 / n, 1.05, 2.72, 2.32, R1 if k % 2 == 0 else W1, 'SIDING' if 0 else 'METAL', ends=False, th=.03)
        else: q.shed(-1.75, 1.75, 1.05, 2.72, 2.32, (.80, .55, .50), 'METAL')
        if lod == 0:
            [q.cyl((x, 2.3, 1.0), (x, 1.75, .02), .014, .014, 4, 'METAL', ALU) for x in (-1.7, 1.7)]; [q.cyl((-1.25 + k * .2, 1.05, .25), (-1.25 + k * .2, 1.30, .25), .045, .035, 7, 'METAL', c) for k, c in enumerate(((.75, .06, .10), (.10, .50, .16), (.80, .62, .06), (.06, .26, .62), (.60, .16, .46)))]; q.bx(.3, .7, 1.05, 1.5, .08, .38, 'METAL', (.22, .45, .56)); q.cyl((.5, 1.5, .23), (.5, 1.68, .23), .13, .16, 9, 'METAL', STEEL)
        if lod < 2:
            q.pole(2.25, .55, -.1, 2.9, .02, 'GALV', n=5); q.two([(2.27, 1.45, .55), (2.95, 1.42, .62), (2.95, 2.75, .62), (2.27, 2.78, .55)], 'SIDING', (.84, .86, .86), 6); q.two([(2.27, 1.45, .567), (2.95, 1.42, .637), (2.95, 1.75, .637), (2.27, 1.80, .567)], 'SIDING', (.12, .32, .62), 6, gap=.008); q.text('氷', 2.61, 2.28, .55, .635, 'SIDING', (.75, .06, .05), 6)
            q.bx(-1.6, 1.6, 2.98, 3.72, -.55, -.45, 'METAL', (.12, .36, .58)); q.text('ICE', -.45, 3.35, .5, -.43, 'METAL', (.88, .88, .84)); q.text('氷', .95, 3.35, .55, -.43, 'METAL', (.88, .88, .84))
        else: q.bx(-1.6, 1.6, 2.95, 3.72, -.55, -.45, 'METAL', (.12, .36, .58), 0, 'd')
    m.on('f', 0, front); m.on('r', W, lambda q: (q.door(2.2, .15, (.12, .36, .58)), q.ac(.8))); m.on('l', -W, lambda q: (q.win(-1.6, 1.7, 1.1, .8), q.crate(-2.7, 0, .4, 0, (.7, .68, .62), 3)))
    if lod == 0: m.table(-2.6, 1.0 - 2.0); m.shade(-2.6, -1.0, 0, 1.1, 2.2, (.14, .38, .56), (.86, .86, .82))
    return m
def guard(lod): # lifeguard station: white tower room on a concrete foot, big windows, red stripe, ramp, rescue boards
    m = B(lod, 73, 7); C = (.88, .88, .86); Rd = (.70, .10, .05); W = 2.6; m.mass(-W, W, -7, -1.6, 0, 2.8, 1, (1, 1, 1)); m.bx(-W - .9, W + .9, 2.8, 3.0, -7.6, -.2, 'CONCRETE', (.66, .65, .62)); m.mass(-W + .5, W - .5, -6.2, -2.4, 3.0, 5.7, 6, C); m.bx(-W + .1, W - .1, 5.7, 5.88, -6.7, -1.7, 'METAL', C); m.flat(-W + .1, W - .1, -6.7, -1.7, 5.89, 'ROOF') if lod < 2 else None
    def room(q, a, b): # window band around the look-out room
        n = 3 if lod < 2 else 1
        if lod == 2: q.poly([(a, 3.95, .03), (b, 3.95, .03), (b, 5.3, .03), (a, 5.3, .03)], 'GLASS'); return
        for k in range(n): q.win(a + (b - a) * (k + .5) / n, 4.62, (b - a) / n - .12, 1.35, fr=C)
        q.bx(a - .15, b + .15, 3.42, 3.66, .0, .03, 'METAL', Rd)
    m.on('f', -2.4, lambda q: room(q, -1.95, 1.95)); m.on('r', W - .5, lambda q: room(q, 2.55, 6.05)); m.on('l', -W + .5, lambda q: room(q, -6.05, -2.55)); m.on('b', -6.2, lambda q: q.door(.8, 3.0, Rd))
    def front(q):
        q.poly([(-2.2, .1, .03), (.4, .1, .03), (.4, 2.4, .03), (-2.2, 2.4, .03)], 'SIDING', (.66, .13, .08), 4); q.door(1.6, .05, (.75, .75, .72))
        if lod < 2: q.surf(-1.9 - .9, .05, .25, 2.6, col=(.80, .62, .10), band=Rd)
        if lod == 0: q.surf(-3.3, .05, .25, 2.6, col=(.80, .62, .10), band=Rd)
    m.on('f', -1.6, front)
    if lod < 2:
        m.rail([(-W - .85, -7.5), (-W - .85, -.25), (W + .85, -.25), (W + .85, -5.6)], 1.0, 3.0, 'METAL', C, 0, .025); m.stairs(W + .05, W + .95, -1.6, 0, -6.0, 3.0, 'METAL', (.55, .56, .55), 0, True); [m.bx(x - .1, x + .1, -.5, 2.8, -.55, -.35, 'CONCRETE', (.66, .65, .62)) for x in (-W - .7, W + .7)]
        m.cyl((-1.6, 5.88, -5.8), (-1.6, 9.2, -5.8), .05, .03, 6 if lod == 0 else 3, 'METAL', C); q = B(lod, 5); flag(q, 1.5, .95, [(.70, .10, .05), (.80, .62, .10)]); m.add(q, (-1.6, 8.1, -5.8), -.5)
        m.box((1.5, 6.15, -3.2), (.22, .16, .22), 'METAL', C); m.cyl((1.5, 6.3, -3.2), (1.5, 6.35, -2.7), .06, .26, 8 if lod == 0 else 4, 'METAL', C); m.bx(-1.4, 1.4, 5.58, 5.66, -1.75, -1.72, 'EMISSIVE', (.9, .96, 1), 40)
        n = 12 if lod == 0 else 6; m.tube([V(-W - .85 + .06, 3.5 + math.cos(k * 2 * PI / n) * .33, -3 + math.sin(k * 2 * PI / n) * .33) - V(.12, 0, 0) for k in range(n + 1)], .07, 5 if lod == 0 else 3, 'METAL', (.80, .28, .06))
    return m
def flag(m, L, H, cols, amp=.10, n=7): # cloth in the wind, from the pole at x = 0 to x = L
    n = n if m.lod == 0 else 3; P = lambda t, v: (L * t, H * v - .22 * L * t * t, amp * math.sin(t * 7.5) * (t + .15)); k = len(cols)
    for j, c in enumerate(cols):
        for i in range(n): m.two([P(i / n, j / k), P((i + 1) / n, j / k), P((i + 1) / n, (j + 1) / k), P(i / n, (j + 1) / k)], 'SIDING', c, 6, gap=.004)

# ============================================================ inns, shops and public buildings
def seafood(lod): # restaurant whose terrace stands on posts over the sea at the back; big lamps, crab-red sign, water tanks
    m = B(lod, 76, 6); W = 6.0; m.base(-W, W, -8.4, 0, .35); m.mass(-W, W, -8.4, 0, .35, 3.3, 2, (.30, .22, .16)); yt = m.roof(-W, W, -8.4, 0, 3.3, 2.0, 1.0, SEA, wall=(2, (.30, .22, .16)))
    if lod < 2:
        m.bx(-W, W, .1, .35, -15.5, -8.4, 'WOOD', PALE); [m.pole(x, z, -4, .1, .14, 'WOOD', (.30, .26, .22), 8) for x in (-5.7, -1.9, 1.9, 5.7) for z in (-10.2, -12.8, -15.2)]; m.rail([(W - .08, -8.4), (W - .08, -15.4), (-W + .08, -15.4), (-W + .08, -8.4)], 1.0, .35, 'WOOD', PALE, .18, .028); [m.pole(x, z, .35, 3.1, .07, 'WOOD', PALE) for x in (-5.7, 0, 5.7) for z in (-11.8, -15.2)]
        [m.bx(-W, W, 3.0, 3.12, z - .05, z + .05, 'WOOD', PALE) for z in (-11.8, -15.2)]; [m.bx(-W + k * .8 - .03, -W + k * .8 + .03, 3.12, 3.2, -15.6, -8.4, 'WOOD', PALE) for k in range(16 if lod == 0 else 0)]; m.two([(-5.6, 3.22, -15.4), (5.6, 3.22, -15.4), (5.6, 3.3, -9), (-5.6, 3.3, -9)], 'SIDING', (.72, .66, .52), 6)
    else: m.bx(-W, W, -.6, 1.2, -15.5, -8.4, 'WOOD', PALE, 0, 'fd')
    def front(q):
        q.shop(-5.2, -1.8, .9, 2.7, fr=SLAT); q.slide(.2, .4, 2.4, 2.1, glow=30); q.shop(2.4, 5.4, .9, 2.7, fr=SLAT); q.step(-1.2, 1.6, 0, .4, 1, .6); q.noren(.2, 2.55, 2.3, .7, 5, (.08, .14, .30), t='食堂', z=.12)
        if lod < 2: q.board('海食堂', -2.6, 3.55, .85, 4.2, (.72, .10, .05), (.90, .86, .76), z=.62, lit=9, frame=DARK); q.bx(3.0, 5.3, .35, .95, .35, .95, 'METAL', (.35, .37, .38)); q.poly([(3.05, .955, .9), (5.25, .955, .9), (5.25, .955, .4), (3.05, .955, .4)], 'WATER', (.1, .4, .4))
        for x in (-5.5, -1.45, 1.9, 5.7): q.lamp(x, 2.45, .65, .22, .56, glow=34, col=(1, .30, .14))
        q.crate(-4.6, 0, .5, 0, (.60, .58, .52), 4); q.crate(-3.7, 0, .5, .1, (.60, .58, .52), 3); q.floats(-W + .15, 2.6, .2, 7, .15); q.rope(-2.7, 0, .5)
    m.on('f', 0, front); m.on('b', -8.4, lambda q: [q.win(x, 1.6, 2.2, 1.9, fr=SLAT) for x in (-4.2, -1.4, 1.4, 4.2)] if lod < 2 else None); m.on('r', W, lambda q: (q.win(2.4, 1.8, 1.7, 1.2, fr=SLAT), q.win(6.0, 1.8, 1.1, .9, fr=SLAT), q.ac(4.3), q.gas(7.2))); m.on('l', -W, lambda q: (q.win(-2.4, 1.8, 1.7, 1.2, fr=SLAT), q.ac(-5.2), q.ac(-6.4), q.pipe(-8.0, 0, 3.2)))
    if lod == 0: [m.table(x, -13.6, .35) for x in (-4.3, -1.4, 1.5, 4.4)]; m.table(-3, -10.3, .35); m.table(3, -10.3, .35); [m.lamp(x, 2.7, -13.4, .15, .34) for x in (-2.9, 2.9)]
    m.cyl((3.9, 4.2, -6.0), (3.9, 6.0, -6.0), .22, .22, 10 if lod == 0 else 4, 'METAL', STEEL) if lod < 2 else None; return m
def hotel(lod): # five floors, curved corner stair, balconies with coloured fronts, roof terrace with a sign
    m = B(lod, 80, 22); W, D = 10.5, 12.0; C = (.98, .97, .94); T = (.16, .44, .50); fy = [4.0 + 3.2 * k for k in range(5)]; top = fy[4]; z1 = -1.6; m.base(-W, W, -D, z1, .3); m.mass(-W, W, -D, z1, .3, top, 1, C); m.flat(-W, W, -D, z1, top, 'ROOF', CON)
    n = 6; bw = 16.8 / n; x0 = -W + .5
    def front(q):
        for f in range(4):
            y = fy[f]
            for k in range(n):
                x = x0 + (k + .5) * bw; q.win(x, y + 1.15, 2.0, 2.0, 0, (.75, .75, .72), sill=False)
                if lod < 2:
                    q.bx(x - bw / 2 + .06, x + bw / 2 - .06, y - .12, y + .06, 0, 1.45, 'CONCRETE', (.74, .73, .70), 0, 'b'); q.bx(x - bw / 2 + .1, x + bw / 2 - .1, y + .10, y + .92, 1.36, 1.42, 'METAL', T if (k + f) % 2 else (.80, .80, .77), 0, 'ud' if lod else '')
                    if lod == 0: q.bx(x - bw / 2 + .06, x + bw / 2 - .06, y + 1.02, y + 1.07, 1.35, 1.43, 'METAL', STEEL); q.bx(x + bw / 2 - .06, x + bw / 2, y + .06, y + 2.3, 0, 1.45, 'CONCRETE', (.80, .79, .75)); q.ac(x + .85, y + .06, .3) if (k * 3 + f) % 4 == 0 else None; q.wash(x - 1.0, x + .4, y + 1.9, 1.0) if (k * 5 + f * 3) % 7 == 0 else None
                    if lod == 1: q.bx(x + bw / 2 - .06, x + bw / 2, y + .06, y + 2.3, 0, 1.45, 'CONCRETE', (.80, .79, .75), 0, 'bud')
                    if lod == 0: [q.bx(x + sg * (bw / 2 - .1) - .02, x + sg * (bw / 2 - .1) + .02, y + .06, y + 1.02, 1.3, 1.44, 'METAL', STEEL) for sg in (-1, 1)]
            if lod == 2: q.poly([(x0, y - .1, .2), (x0 + 16.8, y - .1, .2), (x0 + 16.8, y + .5, .2), (x0, y + .5, .2)], 'METAL', (.50, .62, .62))
        [q.shop(a, b, y, 3.0, fr=(.72, .72, .70), n=k) for a, b, y, k in (((-9.8, 6.2, .45, 1),) if lod == 2 else ((-9.8, -3.2, .45, 5), (-2.6, 2.2, .3, 4), (2.9, 6.2, .45, 3)))]
        if lod < 2: q.bx(-3.4, 3.0, 3.25, 3.5, 0, 3.0, 'SIDING', (.90, .90, .87), 6); q.bx(-3.4, 3.0, 3.30, 3.45, 3.0, 3.03, 'EMISSIVE', (1, .85, .6), 22); [q.cyl((x, 0, 2.7), (x, 3.25, 2.7), .11, .11, 10 if lod == 0 else 5, 'METAL', (.82, .82, .80), caps=False) for x in (-3.0, 2.6)]; q.bx(-3.4, 3.0, .02, .28, 0, 3.0, 'STONE', (.66, .62, .56), 2)
    m.on('f', z1, front); r = 2.2; cx, cz = W - r, z1 + .35; k = {0: 18, 1: 9, 2: 5}[lod]; m.cyl((cx, -2.5, cz), (cx, top + 2.6, cz), r, r, k, 'SIDING', (1, .99, .96), 1, caps=True)
    if lod < 2: [m.add(_pane(lod, 1.0, 1.9, 90 + f), (cx + math.sin(a) * (r - .02), 5.1 + 3.2 * f, cz + math.cos(a) * (r - .02)), a) for f in range(4) for a in (-.45, .45, 1.2)]
    m.on('b', -D, lambda q: [q.win(-W + 1.6 + k * 2.6, 5.4 + f * 3.2, 1.7, 1.3, fr=(.75, .75, .72)) for f in range(4) for k in range(8)] if lod < 2 else None)
    for sd, x, g in (('r', W, 1), ('l', -W, -1)): m.on(sd, x, lambda q: [q.win(g * 7.0, 5.4 + f * 3.2, 1.1, 1.3, fr=(.75, .75, .72)) for f in range(4)] if lod < 2 else None)
    if lod < 2:
        m.rail([(cx - r, z1 - .1), (-W + .1, z1 - .1), (-W + .1, -D + .1), (W - .1, -D + .1), (W - .1, z1 - 1)], 1.1, top, 'METAL', (.8, .8, .78), 0, .03, posts=2.5); m.bx(-6.5, .5, top, top + 2.7, -10.5, -6.0, 'SIDING', C, 1); m.bx(-7, 1, top + 2.7, top + 2.85, -11, -4.2, 'CONCRETE', (.70, .69, .66)); [m.pole(x, -4.5, top, top + 2.7, .07, 'METAL', STEEL) for x in (-6.7, .7)]
        m.bx(-9.0, -1.0, top + 1.1, top + 1.2, z1 - .55, z1 - .45, 'METAL', STEEL) ; m.on('f', z1 - .45, lambda q: (q.text('HOTEL', -5.0, top + 2.05, 1.7, 0, 'EMISSIVE', (1, .45, .28), 60, w=.22), [q.bx(x - .04, x + .04, top, top + 2.9, -.12, -.04, 'METAL', STEEL) for x in (-8.6, -6.8, -5.0, -3.2, -1.4)]))
        [m.box((4.5 + i * 1.6, top + .75, -9), (.6, .55, .45), 'METAL', (.62, .63, .60)) for i in range(3)]; m.cyl((5.4, top, -5.8), (5.4, top + 1.9, -5.8), 1.0, 1.0, 12 if lod == 0 else 6, 'METAL', (.75, .76, .74))
    if lod == 0: [m.shade(x, z1 - 2.2, top, 1.2, 2.2, WHITE, T) for x in (-8.6, -1.2)]; [A.pot(m, x, .6, 2.0, m.r) for x in (-3.9, 3.5)]
    return m
def guest(lod): # old seaside inn: long timber house, glazed gallery on both floors, big lantern sign
    m = B(lod, 84, 13); W, D = 6.8, 8.8; P = (.98, .94, .86); m.base(-W, W, -D, 0, .4, 'STONE', (.52, .50, .46), 1); m.mass(-W, W, -D, 0, .4, 6.1, 3, P); yt = m.roof(-W, W, -D, 0, 6.1, 2.4, 1.0, GREY, style='irimoya', rafters=False, wall=(3, P), ends=lod == 0)
    def front(q):
        q.shed(-W - .3, W + .3, 1.3, 3.65, 3.0, GREY, br=0)
        for k in range(6): x = -W + 1.25 + k * 2.26; q.slide(x, 3.85, 2.05, 1.85, col=SLAT, glow=20, bars=False)
        for k in range(6):
            x = -W + 1.25 + k * 2.26
            if k == 3: q.slide(x, .5, 2.0, 2.05, glow=30, bars=False); continue
            q.win(x, 1.65, 1.9, 1.7, fr=SLAT)
        if lod < 2:
            [q.bx(-W + .12 + k * 2.26 - .07, -W + .12 + k * 2.26 + .07, .4, 6.1, 0, .11, 'WOOD', SLAT) for k in range(7)]; [q.bx(-W, W, y, y + .12, 0, .13, 'WOOD', SLAT) for y in (2.75, 3.7, 5.78)]; q.bx(-W, W, 3.72, 3.8, .1, .75, 'WOOD', OLD); q.rail([(-W, .1), (-W, .72), (W, .72), (W, .1)], .75, 3.8, 'WOOD', SLAT, .13, .018, posts=2.26); q.step(.6, 3.0, 0, .5, 1, .6); [q.bx(x - .07, x + .07, -.3, 3.05, 1.05, 1.19, 'WOOD', SLAT) for x in (-W - .1, .45, 3.1, W + .1)]
            q.on('r', W + .02, lambda z: None); q.bx(-5.2, -4.0 + .55, 3.9, 3.9, 1.3, 1.3, 'WOOD') if 0 else None
        q.noren(1.8, 2.6, 2.0, .65, 4, (.30, .10, .07), t='', z=.6)
        if lod < 2: q.board('民宿', 1.78, 3.92, .62, 2.0, (.80, .74, .60), DARK, z=1.32, frame=SLAT); q.lamp(.75, 2.2, .95, .26, .8, (1, .72, .45), 40); q.lamp(2.85, 2.2, .95, .26, .8, (1, .72, .45), 40)
        if lod == 0: [A.pot(q, -6.2 + k * .55, .5, q.r.uniform(1, 1.6), q.r) for k in range(4)]
    m.on('f', 0, front)
    for sd, x, g in (('r', W, 1), ('l', -W, -1)): m.on(sd, x, lambda q: (q.win(g * 2.2, 4.8, 1.5, 1.3, fr=BRONZE), q.win(g * 6.2, 4.8, 1.5, 1.3, fr=BRONZE), q.win(g * 2.6, 1.8, 1.1, 1.1, fr=BRONZE), q.win(g * 6.4, 1.8, 1.1, 1.1, fr=BRONZE), q.ac(g * 4.4), q.ac(g * 4.5, 3.6), q.pipe(g * 8.5, 0, 6)))
    m.on('b', -D, lambda q: [q.win(x, y, 1.5, 1.2, fr=BRONZE) for x in (-5, -1.8, 1.8, 5) for y in (4.8, 1.8)] if lod < 2 else None); return m
def market(lod): # open fish market: steel hall with a raised ridge light, columns, stalls, tubs and hoses
    m = B(lod, 87, 4); W, D = 13, 13.0; S = (.52, .58, .58); h = 5.2; rise = 2.2; rc = (.50, .53, .52)
    m.bx(-W, W, -2.5, .22, -D, 0, 'CONCRETE', (.46, .46, .44), 0, 'd'); zc = -D / 2; m.roof(-W, W, -D, 0, h, rise, .9, rc, 'SIDING', wall=(4, S)); m.bx(-W + 1.5, W - 1.5, h + rise - .5, h + rise + .75, zc - 1.1, zc + 1.1, 'SIDING', S, 4, 'du'); m.roof(-W + 1.5, W - 1.5, zc - 1.1, zc + 1.1, h + rise + .75, .4, .35, rc, 'SIDING', wall=(4, S))
    m.on('b', -D, lambda q: (q.poly([(-W, .2, 0), (W, .2, 0), (W, h, 0), (-W, h, 0)], 'SIDING', S, 4), q.poly([(W, .2, -.12), (-W, .2, -.12), (-W, h, -.12), (W, h, -.12)], 'SIDING', tuple(c * .8 for c in S), 4) if lod < 2 else None)); m.on('f', 0, lambda q: q.poly([(-W, 4.2, 0), (W, 4.2, 0), (W, h, 0), (-W, h, 0)], 'SIDING', S, 4)); m.poly([(W, 4.2, -.1), (-W, 4.2, -.1), (-W, h, -.1), (W, h, -.1)], 'SIDING', S, 4)
    for sd, X, a, b in (('r', W, 5.5, D), ('l', -W, -D, -5.5)): m.on(sd, X, lambda q: (q.poly([(a, .2, 0), (b, .2, 0), (b, h, 0), (a, h, 0)], 'SIDING', S, 4), q.poly([(b, .2, -.1), (a, .2, -.1), (a, h, -.1), (b, h, -.1)], 'SIDING', S, 4) if lod < 2 else None, q.poly([(0 if sd == 'r' else -5.5, 4.2, 0), (5.5 if sd == 'r' else 0, 4.2, 0), (5.5 if sd == 'r' else 0, h, 0), (0 if sd == 'r' else -5.5, h, 0)], 'SIDING', S, 4)))
    if lod == 2: m.poly([(-W + .2, .2, -4), (W - .2, .2, -4), (W - .2, 4.2, -4), (-W + .2, 4.2, -4)], 'METAL', (.05, .055, .06)); [m.bx(x - .15, x + .15, .2, 4.2, -.3, 0, 'METAL', S, 0, 'udb') for x in (-W + .15, 0, W - .15)]; return m
    for x in [-W + .15 + k * (2 * W - .3) / 5 for k in range(6)]:
        m.bx(x - .14, x + .14, .2, h, -.32, -.02, 'METAL', (.36, .44, .46)); 
        for e in (0, 1):
            a, b = V(x, h - .15, -.2 - e * (D - .4)), V(x, h + rise - .3, zc); m.cyl(a, b, .11, .11, 4, 'METAL', (.36, .44, .46), smooth=False)
        m.bx(x - .06, x + .06, h - .2, h - .06, -D + .2, -.2, 'METAL', (.36, .44, .46))
    if lod == 0:
        for x in (-9.5, -4.8, 0, 4.8, 9.5): m.bx(x - .8, x + .8, h - .55, h - .47, -4.1, -3.9, 'EMISSIVE', COOL, 90); m.bx(x - .8, x + .8, h - .55, h - .47, -9.1, -8.9, 'EMISSIVE', COOL, 90); [m.cyl((x + a, h - .47, -4), (x + a, h - .1, -4), .01, .01, 3, 'METAL', DARK) for a in (-.6, .6)]
        tub = [(.12, .24, .36), (.62, .60, .54), (.45, .24, .10), (.14, .30, .30)]
        for i in range(9):
            for j in range(2):
                if m.r.random() < .8: m.crate(-10.5 + i * 2.5 + m.r.uniform(-.3, .3), .22, -2.6 - j * 2.2, m.r.uniform(-.15, .15), tub[m.r.randrange(4)], m.r.randrange(1, 5))
        for x in (-8, -3, 2, 7): m.bx(x - 1.3, x + 1.3, .95, 1.02, -7.8, -6.8, 'METAL', (.62, .64, .64)); [m.bx(x + a - .03, x + a + .03, .22, .95, z - .03, z + .03, 'METAL', STEEL) for a in (-1.2, 1.2) for z in (-7.7, -6.9)]; [m.box((x - .9 + k * .45, 1.06, -7.3 + .1 * (k & 1)), (.19, .04, .34), 'METAL', m.r.choice([(.45, .50, .54), (.50, .20, .15), (.60, .60, .58)])) for k in range(5)]
        m.crate(11.4, .22, -1.0, 0, (.12, .24, .36), 6); m.crate(10.4, .22, -1.1, .1, (.60, .58, .52), 5)
    m.on('f', 0, lambda q: (q.board('魚市場', 0, 5.3, .8, 3.6, (.80, .80, .76), (.08, .18, .34), z=.95), q.shop(6.6, 10.6, 1.2, 3.0, z=-12.6)))
    m.on('f', -D + .15, lambda q: (q.door(3.5, .22), q.win(-8, 2.6, 2, 1, fr=ALU), q.win(-4, 2.6, 2, 1, fr=ALU))); return m
def netshed(lod): # open timber shed on the quay with nets hung to dry
    m = B(lod, 90, 0); W, D = 5.4, 5.0
    m.roof(-W, W, -D, 0, 3.6, 1.2, .55, (.40, .24, .16), 'RUST', wall=(2, OLD)); xs = [-W + .1 + k * (2 * W - .2) / 4 for k in range(5)] if lod < 2 else [-W + .1, W - .1]
    for x in xs:
        for z in (-.1, -D + .1) if lod < 2 else (-.1,): m.pole(x, z, -2.5 if lod == 0 else -1, 3.6, .09)
        if lod < 2: m.bx(x - .05, x + .05, 3.35, 3.5, -D, 0, 'WOOD', OLD); [m.cyl((x, 2.7, s), (x, 3.4, s + g), .035, .035, 4, 'WOOD', OLD, caps=False) for s, g in ((-.1, -.7), (-D + .1, .7))]
    if lod < 2: [m.bx(-W, W, 3.45, 3.62, z - .06, z + .06, 'WOOD', OLD) for z in (-.1, -D + .1)]; m.bx(-W, W, 2.6, 2.68, -2.55, -2.47, 'WOOD', OLD); m.on('b', -D + .02, lambda q: q.poly([(-W, 0, 0), (0, 0, 0), (0, 3.5, 0), (-W, 3.5, 0)], 'SIDING', OLD, 2)); m.poly([(0, 0, -D + .06), (W, 0, -D + .06), (W, 3.5, -D + .06), (0, 3.5, -D + .06)], 'SIDING', OLD, 2)
    cs = [(.09, .17, .15), (.27, .14, .08), (.10, .14, .20), (.09, .17, .15)]
    if lod < 2:
        for k in range(4): x = xs[k]; m.net(x + .15, xs[k + 1] - .15, .5 + .3 * (k % 2), 2.75, -2.5 if k % 2 else -.15, cs[k])
    netheap(m, -3.6, -3.8, 1.3, .75, (.07, .15, .13)); netheap(m, 2.6, -3.7, 1.5, .9, (.24, .13, .08)) if lod < 2 else None; m.crate(4.6, 0, -1.2, .2, (.12, .24, .36), 3); m.floats(-W + .1, 2.6, .05, 7, .15); m.floats(W - .1, 2.6, .05, 6, .15); m.rope(.4, 0, -1.2, .4, 4)
    if lod == 0: m.bulb(0, 3.2, -1.5)
    return m
def netheap(m, x, z, r, h, col, y=0, seed=4): # pile of folded net with a float line
    k = random.Random(seed + int(r * 100)); n, j = (14, 5) if m.lod == 0 else (6, 2) if m.lod == 1 else (5, 1); vs = []; jit = 1 if m.lod == 0 else 0
    for b in range(j):
        for a in range(n): t = b / j; q = r * (1 - t ** 1.7) * (1 + jit * k.uniform(-.16, .16)) * (1 + .12 * math.sin(a * 2.1)); vs.append((x + math.cos(a * 2 * PI / n) * q * 1.15, y - (.1 if b == 0 else 0) + h * t + (jit * k.uniform(-.05, .07) if b else 0), z + math.sin(a * 2 * PI / n) * q * .85))
    vs.append((x, y + h, z)); m.mesh(vs, [(b * n + a, (b + 1) * n + a, (b + 1) * n + (a + 1) % n, b * n + (a + 1) % n) for b in range(j - 1) for a in range(n)] + [((j - 1) * n + a, j * n, (j - 1) * n + (a + 1) % n) for a in range(n)], 'SIDING', col, 6)
    if m.lod == 0:
        for e in range(4): # loose loops of cord over the pile
            a0 = k.uniform(0, 6); P = [V(x + math.cos(a0 + i * .5) * r * (1.05 - .12 * e) * (.95 - .05 * i * (e & 1)), y + h * (.12 + .22 * e) + .06 + .05 * math.sin(i * 1.7), z + math.sin(a0 + i * .5) * r * .82 * (1.02 - .13 * e)) for i in range(9)]; m.tube(P, .022, 4, 'WOOD', (.55, .47, .30) if e & 1 else tuple(c * 1.6 for c in col))
            if e in (0, 2): [m.ball(p + V(0, .04, 0), .075, 'METAL', FLOAT[1] if e else FLOAT[2], 0, 6, 4) for p in P]
def workshop(lod): # boat builder: tall doors, tin roof, boat on a cradle, rails of the slip run out of the front
    m = B(lod, 93, 5); W, D = 4.8, 12.0; z1 = -5.0; S = (.40, .47, .50); m.base(-W, W, -D, z1, .15); 
    for sd, X, a, b in (('r', W, 5.0, D), ('l', -W, -D, -5.0), ('b', -D, -W, W)): m.on(sd, X, lambda q: q.poly([(a, .1 if lod < 2 else -2.5, 0), (b, .1 if lod < 2 else -2.5, 0), (b, 4.9, 0), (a, 4.9, 0)], 'SIDING', S if sd != 'l' else OLD, 4 if sd != 'l' else 2))
    m.roof(-W, W, -D, z1, 4.9, 1.7, .6, (.42, .25, .17), 'RUST', axis='z', wall=(4, S)); 
    def front(q):
        q.poly([(-W, .1, 0), (-2.7, .1, 0), (-2.7, 4.9, 0), (-W, 4.9, 0)], 'SIDING', OLD, 2); q.poly([(2.7, .1, 0), (W, .1, 0), (W, 4.9, 0), (2.7, 4.9, 0)], 'SIDING', OLD, 2); q.poly([(-2.7, 4.2, 0), (2.7, 4.2, 0), (2.7, 4.9, 0), (-2.7, 4.9, 0)], 'SIDING', OLD, 2); q.poly([(-2.7, .15, -1.2), (2.7, .15, -1.2), (2.7, 4.2, -1.2), (-2.7, 4.2, -1.2)], 'METAL', (.03, .032, .035)) if lod else None
        if lod < 2: [q.bx(a, b, .15, 4.25, .06, .13, 'SIDING', (.33, .42, .44), 2) for a, b in ((-4.7, -2.4), (2.4, 4.7))]; q.bx(-4.8, 4.8, 4.28, 4.38, .03, .16, 'METAL', DARK); q.bulb(0, 4.6, .3, .2)
        if lod == 0: [q.bx(a, b, y, y + .12, .13, .16, 'WOOD', (.70, .70, .66)) for a, b in ((-4.7, -2.4), (2.4, 4.7)) for y in (.5, 3.7)]
    m.on('f', z1, front)
    if lod == 0: # inside
        [m.poly(p, 'SIDING', (.20, .20, .19), 2) for p in ([(-W + .1, .1, -D + .1), (W - .1, .1, -D + .1), (W - .1, 4.9, -D + .1), (-W + .1, 4.9, -D + .1)], [(-W + .1, .1, z1), (-W + .1, .1, -D), (-W + .1, 4.9, -D), (-W + .1, 4.9, z1)], [(W - .1, .1, -D), (W - .1, .1, z1), (W - .1, 4.9, z1), (W - .1, 4.9, -D)])]; m.bx(-W + .2, W - .2, .9, .98, -D + .2, -D + .9, 'WOOD', PALE); [m.box((x, 4.3, -8), (.7, .04, .06), 'EMISSIVE', COOL, 80) for x in (-2, 2)]
    if lod < 2:
        [m.bx(x - .05, x + .05, .13, .24, -11, .0, 'METAL', (.25, .15, .10)) for x in (-.8, .8)]; [m.bx(-1.1, 1.1, .02, .14, z - .12, z + .12, 'WOOD', OLD) for z in [-.4 - k * 1.1 for k in range(9 if lod == 0 else 4)]]; m.bx(-1.6, 1.6, -2.5, .03, z1, 0, 'CONCRETE', (.42, .42, .39), 0, 'd')
        q = B(lod); boat(q, 6.6, 2.1, .55, .62, .5, {0: 9, 1: 5}[lod], col=(.80, .80, .76), bot=(.12, .30, .30), band=(.60, .14, .06), rake=.6); q.bx(-.6, .6, .2, 1.45, -1.6, .1, 'METAL', WHITE); q.bx(-.62, .62, .95, 1.3, -1.4, .13, 'GLASS'); m.add(q, (0, 1.05, -3.3), .0)
        for z in (-5.0, -1.9): m.bx(-1.1, 1.1, .24, .5, z - .1, z + .1, 'WOOD', OLD); [m.cyl((s * 1.05, .3, z), (s * .8, 1.05, z), .06, .06, 4, 'WOOD', OLD) for s in (-1, 1)]
    m.on('r', W, lambda q: (q.win(7.0, 2.6, 1.7, .9), q.win(10.0, 2.6, 1.7, .9), q.gas(11.2))); m.on('l', -W, lambda q: (q.win(-7.0, 2.6, 1.7, .9), q.floats(-10, 2.4, .1, 6)))
    if lod == 0: m.crate(3.6, 0, -4.2, .1, (.12, .24, .36), 2); m.rope(-3.4, 0, -4.1, .4, 4); [m.cyl((-4.3 + k * .62, 0, -4.5), (-4.3 + k * .62, .88, -4.5), .29, .29, 12, 'METAL', c) for k, c in enumerate(((.08, .20, .36), (.45, .20, .06)))]
    return m
def office(lod): # harbour office: concrete block with a glazed control room, mast and clock
    m = B(lod, 96, 9); C = (.95, .96, .94); W, D = 5.2, 8.4; m.base(-W, W, -D, 0, .3); m.mass(-W, W, -D, 0, .3, 6.6, 1, C); m.flat(-W, W, -D, 0, 6.6, 'ROOF', CON); B1 = (.10, .26, .42)
    if lod < 2: [m.bx(a, b, 6.55, 6.95, c, d, 'CONCRETE', (.66, .66, .63)) for a, b, c, d in ((-W - .08, W + .08, -.15, .08), (-W - .08, W + .08, -D - .08, -D + .15), (-W - .08, -W + .15, -D, -.1), (W - .15, W + .08, -D, -.1))]
    m.mass(-1.0, 3.8, -6.2, -1.6, 6.6, 7.6, 6, (.84, .85, .83)); m.bx(-1.5, 4.3, 9.3, 9.5, -6.7, -1.1, 'METAL', (.80, .81, .79))
    k = 7 if lod == 0 else 5 if lod == 1 else 4; [m.poly([(1.4 + x0 * 2.5, 7.6, -3.9 + z0 * 2.4), (1.4 + x1 * 2.5, 7.6, -3.9 + z1_ * 2.4), (1.4 + x1 * 2.75, 9.3, -3.9 + z1_ * 2.65), (1.4 + x0 * 2.75, 9.3, -3.9 + z0 * 2.65)], 'GLASS') for (x0, z0), (x1, z1_) in (((-1, 1), (1, 1)), ((1, 1), (1, -1)), ((1, -1), (-1, -1)), ((-1, -1), (-1, 1)))]
    def front(q):
        for x in (-3.6, -.6, 2.4): q.win(x + .3, 4.9, 2.2, 1.3, fr=ALU)
        q.win(-3.2, 1.7, 2.2, 1.4, fr=ALU); q.shop(.0, 2.4, .35, 2.6, fr=ALU); q.win(3.9, 1.7, 1.5, 1.4, fr=ALU)
        if lod < 2: q.bx(-.5, 2.9, 2.85, 3.02, 0, 1.4, 'CONCRETE', (.66, .66, .63)); q.bx(-W, W, 3.35, 3.65, .0, .025, 'METAL', B1); q.board('海', -4.6, 6.0, .5, .75, WHITE, B1); q.step(-.4, 2.8, 0, .35, 1, 1.1); q.cyl((4.4, 5.97, 0), (4.4, 5.97, .09), .42, .42, 16 if lod == 0 else 7, 'METAL', WHITE)
        if lod == 0: q.bx(4.385, 4.415, 5.97, 6.27, .10, .11, 'METAL', DARK); q.bx(4.4, 4.6, 5.955, 5.985, .10, .11, 'METAL', DARK); q.bx(3.2, 3.7, .3, 1.2, .1, .5, 'METAL', (.62, .10, .07)); [q.bx(x, x + .06, 0, 1.0, .9, .96, 'METAL', (.75, .60, .10)) for x in (-4.4, -3.0, -1.6)]
    m.on('f', 0, front); m.on('r', W, lambda q: (q.win(2.2, 4.9, 1.7, 1.3), q.win(5.6, 4.9, 1.7, 1.3), q.win(2.2, 1.7, 1.7, 1.3), q.win(5.6, 1.7, 1.7, 1.3), q.pipe(7.9, 0, 6.5))); m.on('l', -W, lambda q: (q.win(-3.0, 4.9, 1.7, 1.3), q.win(-6.4, 4.9, 1.7, 1.3), q.door(-3, .3), q.ac(-5), q.ac(-6.2))); m.on('b', -D, lambda q: (q.win(3, 4.9, 1.7, 1.3), q.win(-2, 4.9, 1.7, 1.3), q.win(1, 1.7, 1.7, 1.3)))
    if lod < 2:
        m.cyl((-3.4, 6.6, -5), (-3.4, 14.2, -5), .10, .05, 7 if lod == 0 else 3, 'METAL', (.80, .80, .78)); [m.cyl((-3.4 - l, y, -5), (-3.4 + l, y, -5), .03, .03, 5 if lod == 0 else 3, 'METAL', (.80, .80, .78)) for y, l in ((12.4, 1.3), (10.6, .8))]; m.cyl((-3.4, 9.2, -5), (-3.4, 9.2, -4.6), .05, .45, 10 if lod == 0 else 5, 'METAL', WHITE); q = B(lod, 6); flag(q, 1.3, .85, [(.84, .84, .82), (.62, .10, .07)]); m.add(q, (-4.6, 11.4, -5), -.4)
        m.rail([(-W + .1, -.35), (W - .1, -.35)], 1.1, 6.6, 'METAL', (.8, .8, .78), 0, .025); m.cyl((3.2, 9.5, -5.6), (3.2, 10.6, -5.6), .04, .04, 5 if lod == 0 else 3, 'METAL', STEEL); m.bx(2.3, 4.1, 10.6, 10.72, -5.68, -5.52, 'METAL', WHITE)
    return m
def school(lod): # small island school: two floors, long window rows, clock gable, porch
    m = B(lod, 99, 14); W, D = 13.0, 8.4; C = (.99, .97, .92); z1 = -.6; m.base(-W, W, -D, z1, .45); m.mass(-W, W, -D, z1, .45, 6.9, 3, C); m.roof(-W, W, -D, z1, 6.9, 1.7, .6, (.28, .36, .36), 'SIDING', style='hip', ends=False)
    m.mass(-2.3, 2.3, z1 - 1, 0, .45 if lod < 2 else -2.5, 8.6, 3, C); yt = m.roof(-2.3, 2.3, -4.6, 0, 8.6, 1.1, .4, (.28, .36, .36), 'SIDING', axis='z', wall=(3, C)); F = (.70, .71, .69)
    def rows(q, s=1):
        for y in (5.3, 1.95):
            for k in range(3 if lod else 6):
                for g in (-1, 1): w = 3.3 if lod else 1.55; q.win(g * (2.9 + (k + .5) * 9.7 / (3 if lod else 6)), y, w, 1.7, fr=F)
        if lod < 2: [q.bx(g * 7.8 - 5.15, g * 7.8 + 5.15, y, y + .14, 0, .5, 'CONCRETE', (.70, .69, .65)) for y in (6.35, 3.0) for g in (-1, 1)]; [q.pipe(x, .2, 6.8, .09) for x in (-12.8, 12.8)]
    m.on('f', z1, rows); m.on('b', -D, lambda q: rows(q) if lod < 2 else None)
    def mid(q):
        q.shop(-1.6, 1.6, .5, 2.7, fr=F, n=4); q.win(0, 5.2, 1.7, 1.5, fr=F); n = 18 if lod == 0 else 8 if lod == 1 else 5; q.cyl((0, 7.5, -.02), (0, 7.5, .07), .72, .72, n, 'METAL', (.86, .86, .83)); 
        if lod < 2: q.bx(-2.6, 2.6, 3.1, 3.32, 0, 1.5, 'CONCRETE', (.72, .71, .67)); q.text('小学校', 0, 3.72, .55, .03, 'METAL', (.16, .13, .10)); q.step(-2.0, 2.0, 0, .45, 2, .5)
        if lod == 0: [q.bx(x - .12, x + .12, 0, 3.1, 1.2, 1.44, 'CONCRETE', (.72, .71, .67)) for x in (-2.4, 2.4)]; q.bx(-.03, .03, 7.48, 8.05, .075, .09, 'METAL', DARK); q.bx(-.02, .40, 7.47, 7.53, .075, .09, 'METAL', DARK); [q.box((math.sin(k * PI / 6) * .62, 7.5 + math.cos(k * PI / 6) * .62, .075), (.025, .045, .01), 'METAL', DARK) for k in range(12)]
    m.on('f', 0, mid); m.on('r', W, lambda q: (q.win(4.4, 5.3, 1.5, 1.5, fr=F), q.win(4.4, 1.95, 1.5, 1.5, fr=F))); m.on('l', -W, lambda q: (q.win(-4.4, 5.3, 1.5, 1.5, fr=F), q.door(-4.4, .45), q.ac(-6.4)))
    if lod < 2: m.cyl((4.6, 0, .9), (4.6, 7.5, .9), .06, .04, 7 if lod == 0 else 3, 'METAL', (.8, .8, .78)); [m.bx(x0, x1, -.2, .35, .55, .9, 'CONCRETE', (.55, .54, .50)) for x0, x1 in ((-12, -4), (6, 12))]
    return m
def bath(lod): # seaside bath house: curved gable over the entrance, tall chimney, steam vent on the ridge
    m = B(lod, 102, 2); P = (.99, .97, .91); m.base(-6, 6, -11, -1.4, .4, 'STONE', (.52, .50, .46), 1); m.mass(-6, 6, -11, -1.4, .4, 4.2, 3, P); yt = m.roof(-6, 6, -11, -1.4, 4.2, 2.6, .9, BLACK, style='irimoya', wall=(3, P)); m.bx(-1.5, 1.5, yt - .6, yt + .6, -7.0, -5.4, 'SIDING', OLD, 2, 'db'); m.roof(-1.5, 1.5, -7.0, -5.4, yt + .6, .5, .4, BLACK, ends=False)
    n = 14 if lod == 0 else 6 if lod == 1 else 4; H = 2.9; cv = lambda t: 3.25 + .95 * math.exp(-(t * 2.1) ** 2) + .22 * abs(t) ** 3; X = [-H + 2 * H * i / n for i in range(n + 1)]; Y = [cv(x / H) for x in X]
    for a, b, c, d in zip(X, X[1:], Y, Y[1:]):
        m.poly([(a, c, .5), (b, d, .5), (b, d, -2.8), (a, c, -2.8)], 'KAWARA', BLACK, 1, [(0, a), (3.3, a), (3.3, b), (0, b)] if 0 else [(.5, a + 3), (.5, b + 3), (-2.8, b + 3), (-2.8, a + 3)]); m.poly([(a, c - .3, .5), (b, d - .3, .5), (b, d, .5), (a, c, .5)], 'WOOD', SLAT) if lod < 2 else None; m.poly([(a, c - .3, -2.8), (b, d - .3, -2.8), (b, d - .3, .5), (a, c - .3, .5)], 'WOOD', BROWN) if lod < 2 else None
        if lod < 2: m.poly([(a, 2.9, .1), (b, 2.9, .1), (b, d - .3, .1), (a, c - .3, .1)], 'SIDING', P, 3)
    if lod == 0: m.cyl((0, cv(0) + .08, .55), (0, cv(0) + .08, -2.6), .13, .13, 8, 'KAWARA', BLACK); m.box((0, cv(0) + .16, .5), (.22, .24, .06), 'KAWARA', BLACK); [m.bx(-.05 + x, .05 + x, 2.9, 3.6 - abs(x) * .3, .1, .16, 'WOOD', SLAT) for x in (-.9, 0, .9)]; m.box((0, 3.35, .19), (.5, .11, .04), 'WOOD', (.62, .48, .22))
    if lod < 2: [m.bx(x - .10, x + .10, -.2, 2.95, -.02, .18, 'WOOD', SLAT) for x in (-2.5, 2.5)]; m.bx(-2.7, 2.7, 2.78, 2.96, 0, .16, 'WOOD', SLAT); m.bx(-2.9, 2.9, -.2, .3, -1.4, .3, 'STONE', (.58, .56, .52), 2)
    m.on('f', -1.4, lambda q: (q.slide(-1.15, .42, 1.9, 2.1, glow=30, bars=False), q.slide(1.15, .42, 1.9, 2.1, glow=30, bars=False), q.win(-4.3, 1.9, 1.5, 1.1, fr=BRONZE), q.win(4.3, 1.9, 1.5, 1.1, fr=BRONZE))); m.on('f', 0, lambda q: (q.noren(0, 2.72, 3.6, 1.0, 5, (.08, .15, .36), t='ゆ', z=.0), q.lamp(-2.1, 2.2, .35, .24, .7, (1, .72, .45), 40), q.lamp(2.1, 2.2, .35, .24, .7, (1, .72, .45), 40)))
    k = 14 if lod == 0 else 6 if lod == 1 else 4; m.cyl((4.0, -.5, -9.4), (4.0, 15.5, -9.4), .62, .42, k, 'SIDING', (.62, .56, .50), 6, caps=False); m.cyl((4.0, 14.9, -9.4), (4.0, 15.5, -9.4), .52, .52, k, 'METAL', (.08, .08, .08)) if lod < 2 else None; m.on('f', -8.9, lambda q: q.text('ゆ', 4.0, 13.0, .7, .12, 'METAL', DARK)) if lod < 2 else None
    if lod == 0: [m.cyl((4.0, y, -9.4), (4.0, y + .08, -9.4), .62, .62, 14, 'METAL', (.30, .20, .15)) for y in (5, 8, 11)]
    for sd, x, g in (('r', 6, 1), ('l', -6, -1)): m.on(sd, x, lambda q: (q.win(g * 3.6, 3.0, 2.0, .8, fr=BRONZE), q.win(g * 6.4, 3.0, 2.0, .8, fr=BRONZE), q.win(g * 9.2, 1.9, 1.1, 1.0, fr=BRONZE), q.pipe(g * 10.7, 0, 4.1), q.ac(g * 5)))
    m.on('b', -11, lambda q: (q.win(-2, 1.9, 1.5, 1.0, fr=BRONZE), q.door(1.5, .4), q.gas(3.4))); return m
def post(lod): # tiny white post office on the shore with a pale blue tiled roof, like a branch-line station
    m = B(lod, 105, 5); W, D = 3.3, 4.2; TB = (.36, .47, .54); m.base(-W, W, -D, 0, .25, out=.25); m.mass(-W, W, -D, 0, .25, 3.0, 1, (1, 1, 1)); yt = m.roof(-W, W, -D, 0, 3.0, 1.15, .5, TB, verge=.35, wall=(1, (1, 1, 1)), trim=(.80, .79, .75)); Tq = (.40, .62, .62)
    def front(q):
        q.win(-1.95, 1.6, 1.5, 1.25, fr=Tq); q.win(2.0, 1.7, 1.75, 1.3, fr=(.80, .80, .77)); q.door(0, .28, (.30, .24, .19)); q.board('〒', 0, 2.62, .30, 1.0, (.86, .85, .80), (.70, .08, .05))
        if lod == 0:
            q.bx(1.2, 2.7, .62, .67, .35, .75, 'WOOD', (.20, .13, .09)); q.bx(1.2, 2.7, .75, 1.05, .33, .37, 'WOOD', (.20, .13, .09)); [q.bx(x, x + .06, .1, .62, .38, .72, 'METAL', DARK) for x in (1.3, 2.55)]; [q.box((x, y, .03), (w, h, .012), 'METAL', c) for x, y, w, h, c in ((-.95, 1.75, .14, .20, (.80, .66, .20)), (-.95, 1.3, .14, .18, (.82, .80, .74)), (.86, 1.8, .13, .20, (.80, .60, .55)), (1.0, 1.35, .13, .17, (.45, .60, .70)))]
            q.cyl((3.0, 0, .55), (3.0, .95, .55), .17, .17, 14, 'METAL', (.68, .05, .03)); q.cyl((3.0, .95, .55), (3.0, 1.25, .55), .24, .24, 14, 'METAL', (.68, .05, .03)); q.cyl((3.0, 1.25, .55), (3.0, 1.36, .55), .26, .10, 14, 'METAL', (.68, .05, .03)); q.box((3.0, 1.12, .78), (.13, .02, .02), 'METAL', (.03, .03, .03))
            A.bicycle(q, -2.9, .75, 1.6, (.06, .07, .08)); v = A.vending((.66, .06, .05), 1); q.add(v, (-1.05 + .0, .0, .52), 0, .82); q.pipe(-3.2, .2, 2.9); q.pipe(3.2, .2, 2.9)
        elif lod == 1: q.box((3.0, .65, .55), (.2, .65, .2), 'METAL', (.68, .05, .03)); q.box((-1.05, .76, .52), (.41, .75, .30), 'METAL', (.66, .06, .05))
    m.on('f', 0, front); m.on('r', W, lambda q: (q.win(2.0, 1.7, 1.3, 1.1, fr=Tq), q.ac(3.3))); m.on('l', -W, lambda q: (q.win(-2.0, 1.7, 1.3, 1.1, fr=Tq), q.gas(-3.8))); m.on('b', -D, lambda q: (q.win(1.4, 1.7, 1.5, 1.1, fr=Tq), q.door(-1.4, .25)))
    m.pole(-2.9, -1.0, 3.2, 5.4, .05, 'GALV') if lod == 0 else None; return m

# ============================================================ harbour and beach pieces (origin in the middle; quay pieces have the deck at y = 0, everything that floats has the water at y = 0)
def lighthouse(lod, H, r0, r1, bands, base): # H = height of the lamp gallery floor; bands: colours from the foot up
    m = B(lod, 201); n = {0: 32, 1: 14, 2: 8}[lod]; k = len(bands); rr = lambda y: r1 + (r0 - r1) * (1 - y / H) ** 1.5; seg = {0: 12, 1: 6, 2: k if k > 1 else 2}[lod]; seg = max(seg, k) // k * k; W = (.86, .86, .83)
    vs = [(math.cos(a * 2 * PI / n) * rr(H * j / seg), H * j / seg, math.sin(a * 2 * PI / n) * rr(H * j / seg)) for j in range(seg + 1) for a in range(n)]
    for j in range(seg): m.mesh(vs[j * n:(j + 2) * n], [(a, a + n, (a + 1) % n + n, (a + 1) % n) for a in range(n)], 'SIDING', bands[j * k // seg], 6)
    m.cyl((0, -3, 0), (0, .5, 0), r0 + 1.1, r0 + .9, n, 'STONE', (.62, .60, .55), 1); R = r1 * 1.62; m.cyl((0, H - .5, 0), (0, H, 0), r1 * 1.05, R, n, 'SIDING', W, 6); m.cyl((0, H, 0), (0, H + .14, 0), R + .08, R + .08, n, 'CONCRETE', (.6, .6, .57)); lr, lh = r1 * .82, r1 * 1.35
    m.cyl((0, H + .14, 0), (0, H + .9, 0), lr, lr, n, 'METAL', W, caps=False); y = H + .9; m.cyl((0, y + lh, 0), (0, y + lh + r1 * .75, 0), lr * 1.22, .12, n, 'METAL', (.42, .10, .07) if k > 1 else (.16, .22, .20)); m.ball((0, y + lh + r1 * .85, 0), .17, 'METAL', DARK, 0, 6, 4) if lod < 2 else None
    m.cyl((0, y + lh * .22, 0), (0, y + lh * .78, 0), lr * .42, lr * .42, 12 if lod == 0 else 5, 'EMISSIVE', (1, .90, .66), 120)
    if lod < 2:
        g = 10 if lod == 0 else 6; [m.cyl((math.cos(a * 2 * PI / g) * lr * .97, y, math.sin(a * 2 * PI / g) * lr * .97), (math.cos(a * 2 * PI / g) * lr * .97, y + lh, math.sin(a * 2 * PI / g) * lr * .97), .035, .035, 4, 'METAL', W, caps=False) for a in range(g)]; m.cyl((0, y - .02, 0), (0, y + .03, 0), lr * 1.04, lr * 1.04, n, 'METAL', W)
        P = [(math.cos(a * 2 * PI / 20) * R, math.sin(a * 2 * PI / 20) * R) for a in range(21)] if lod == 0 else [(math.cos(a * 2 * PI / 8) * R, math.sin(a * 2 * PI / 8) * R) for a in range(9)]; m.rail(P, 1.05, H + .14, 'METAL', W, .17 if lod == 0 else 0, .02, posts=1.2)
    if lod == 0: [m.cyl((math.cos(a * 2 * PI / g) * lr * .45, y + lh * t, math.sin(a * 2 * PI / g) * lr * .45), (math.cos((a + 1) * 2 * PI / g) * lr * .45, y + lh * t, math.sin((a + 1) * 2 * PI / g) * lr * .45), .03, .03, 4, 'METAL', (.45, .34, .12), caps=False) for a in range(g) for t in (.2, .5, .8)]
    if lod < 2: # door, stairs and small windows winding up the tower
        m.on('f', r0 * .985, lambda q: (q.bx(-.75, .75, .4, 2.9, -.6, .12, 'STONE', (.62, .60, .55), 1), q.bx(-.5, .5, .5, 2.6, .1, .16, 'WOOD', (.12, .24, .30)), q.bulb(0, 3.1, .15))); m.on('f', r0 + 1.0, lambda q: q.step(-1, 1, -.1, .5, 2, .35, 'STONE', (.62, .60, .55), 1))
        for i in range(4):
            a, y = i * 1.9, H * (.25 + .19 * i); q = M(); q.box((0, 0, .02), (.32, .55, .10), 'STONE', (.62, .60, .55), 1); q.poly([(-.2, -.42, .13), (.2, -.42, .13), (.2, .42, .13), (-.2, .42, .13)], 'HOUSEWIN', (1, 1, 1), housewin(.4, .8, 7 + i), [(0, 0), (.4, 0), (.4, .84), (0, .84)]); m.add(q, (math.sin(a) * (rr(y) - .02), y, math.cos(a) * (rr(y) - .02)), a)
    if base: # keeper's annex behind the tower
        m.mass(-3.2, 3.2, -r0 - 5.6, -r0 + .6, 0, 3.1, 6, (.84, .84, .81)); m.roof(-3.2, 3.2, -r0 - 5.6, -r0 + .6, 3.1, 1.2, .4, (.30, .13, .09), style='hip', ends=False); m.on('r', 3.2, lambda q: (q.win(r0 + 1.4, 1.7, 1.1, 1.2), q.win(r0 + 3.8, 1.7, 1.1, 1.2)) if lod < 2 else None); m.on('l', -3.2, lambda q: (q.win(-r0 - 1.4, 1.7, 1.1, 1.2), q.door(-r0 - 3.8, .1)) if lod < 2 else None)
    return m
def tyre(m, x, y, z, r=.42): # tyre hung as a fender on a wall facing +z
    if m.lod: return
    P = [V(x + math.cos(i * PI / 5) * r * .72, y + math.sin(i * PI / 5) * r * .72, z) for i in range(11)]; m.tube(P, r * .30, 5, 'RUBBER', (1, 1, 1), 1); [m.cyl((x + s, y + r * .5, z), (x + s * .6, y + r + .55, z - .10), .012, .012, 3, 'METAL', (.3, .2, .14), caps=False) for s in (-.15, .15)]
def bollard(m, x, z, y=0): n = 9 if m.lod == 0 else 4; c = (.42, .34, .16); m.cyl((x, y, z), (x, y + .34, z), .15, .12, n, 'METAL', c, caps=False); m.cyl((x, y + .34, z), (x, y + .48, z), .21, .19, n, 'METAL', c)
def pier(lod): # 12 m along x, 6 m wide
    m = B(lod, 211); C = (.52, .51, .48); m.bx(-6, 6, -.55, 0, -3, 3, 'CONCRETE', C, 0, 'lr')
    for x in (-4, 0, 4):
        m.bx(x - .4, x + .4, -1.15, -.55, -2.9, 2.9, 'CONCRETE', (.44, .43, .40), 0, 'u')
        for z in (-2.2, 2.2): n = 10 if lod == 0 else 5; m.cyl((x, -7, z), (x, -2.9, z), .34, .34, n, 'CONCRETE', (.17, .18, .13), caps=False); m.cyl((x, -2.9, z), (x, -1.15, z), .34, .34, n, 'CONCRETE', (.40, .39, .36), caps=False)
    for z in (-2.88, 2.88): # low kerbs with gaps for the water, worn yellow
        for a in (-5.9, -1.9, 2.1) if lod == 0 else (-5.9,): m.bx(a, a + (3.8 if lod == 0 else 11.8), 0, .22, z - .12, z + .12, 'METAL', (.43, .39, .27), 0, 'd')
    for z in (-2.45, 2.45): [bollard(m, x, z) for x in (-3, 3)]
    m.on('f', 3, lambda q: [tyre(q, x, -.55, .10) for x in (-5, -1.7, 1.7, 5)]); m.on('b', -3, lambda q: [tyre(q, x, -.55, .10) for x in (-3.4, 0, 3.4)]); m.rope(-3.7, 0, 2.1, .3, 3); return m
def jetty(lod): # 6 m along x, 2.4 m wide, planks
    m = B(lod, 212); n = 20 if lod == 0 else 1
    for k in range(n):
        w = 6 / n
        if lod == 0: c = m.r.uniform(.8, 1.1); m.bx(-3 + k * w + .012, -3 + (k + 1) * w - .012, -.06, m.r.uniform(-.008, 0), -1.2 + m.r.uniform(0, .05), 1.2 - m.r.uniform(0, .05), 'WOOD', tuple(q * c for q in (.46, .41, .35)))
        else: m.bx(-3, 3, -.06, 0, -1.2, 1.2, 'WOOD', (.44, .39, .33))
    for z in (-.95, .95): m.bx(-3, 3, -.26, -.065, z - .07, z + .07, 'WOOD', (.30, .26, .21), 0, 'lr')
    for x in (-1.5, 1.5):
        m.bx(x - .08, x + .08, -.46, -.26, -1.3, 1.3, 'WOOD', (.30, .26, .21))
        for z in (-1.32, 1.32): m.cyl((x, -5, z), (x, .75 if z > 0 else .02, z), .11, .10, 8 if lod == 0 else 4, 'WOOD', (.27, .23, .18))
        if lod == 0: m.cyl((x, -2.2, -1.3), (x, -.5, 1.3), .05, .05, 5, 'WOOD', (.27, .23, .18)); m.tube([V(x + math.cos(i * PI / 4) * .13, .45, 1.32 + math.sin(i * PI / 4) * .13) for i in range(9)], .025, 4, 'WOOD', PALE)
    return m
def tetrapods(lod): # heap of wave breakers
    m = B(lod, 213); r = random.Random(9); n = 8 if lod == 0 else 4; D = [V(0, 1, 0)] + [V(math.cos(a) * .943, -.333, math.sin(a) * .943) for a in (0, 2.0944, 4.1888)]; S = 1.55
    P = [(-3, -1.0, 1.2), (-.4, -1.1, 1.5), (2.4, -1.0, 1.1), (-2.0, -.9, -1.3), (.8, -1.0, -1.2), (3.3, -.9, -1.5), (-1.6, .75, .1), (1.2, .8, .2)]
    for i, p in enumerate(P):
        a, b = r.uniform(0, 6.28), r.uniform(-.5, .5) * (2.2 if i > 5 else 1); c = r.uniform(.85, 1.1); q = [V(d.x * math.cos(b) - d.y * math.sin(b), d.x * math.sin(b) + d.y * math.cos(b), d.z) for d in D]; q = [V(d.x * math.cos(a) + d.z * math.sin(a), d.y, -d.x * math.sin(a) + d.z * math.cos(a)) for d in q]
        for d in q: o = V(*p); m.cyl(o + d * .1, o + d * S, .50, .33, n, 'CONCRETE', tuple(k * c for k in ((.42, .42, .39) if p[1] > 0 else (.31, .32, .27))), caps=lod == 0)
    return m
def quay(lod): # 12 m of harbour wall along x; sea on +z, ground behind at y = 0
    m = B(lod, 214); m.bx(-6, 6, -.7, 0, -.6, .6, 'CONCRETE', (.53, .52, .49), 0, 'lr'); wall(m, -6, 6, -2.3, -.7, .5, 'STONE', (.52, .51, .48), 1); wall(m, -6, 6, -7, -2.3, .5, 'STONE', (.22, .24, .17), 1); wall(m, -6, 6, -2.5, -.7, -.5, 'CONCRETE', (.45, .44, .42), 0, 'b')
    m.bx(-6, 6, 0, .20, .32, .56, 'METAL', (.43, .39, .27), 0, 'dlr'); bollard(m, -3, -.1); bollard(m, 3, -.1)
    m.on('f', .6, lambda q: [tyre(q, x, -.6, .12, .48) for x in (-4.6, -1.9, 1.9, 4.6)])
    if lod == 0:
        for x in (-.24, .24): m.cyl((x, -4.5, .74), (x, .15, .74), .03, .03, 5, 'METAL', (.36, .20, .13)); m.tube([V(x, .15, .74), V(x, .5, .55), V(x, .5, .1), V(x, 0, 0)], .03, 5, 'METAL', (.55, .43, .12))
        [m.cyl((-.24, -4.3 + k * .33, .74), (.24, -4.3 + k * .33, .74), .02, .02, 4, 'METAL', (.36, .20, .13)) for k in range(13)]
    return m
def cabin(q, x, y0, y1, z0, z1, col, win=(1.0, .75), glass=True, n=3): # wheelhouse with raked front and a band of windows
    s = (y1 - y0) * .16; P = [(-x, y0, z1), (x, y0, z1), (x, y1, z1 - s), (-x, y1, z1 - s)]; q.poly(P, 'METAL', col); q.poly([(x, y0, z0), (-x, y0, z0), (-x, y1, z0), (x, y1, z0)], 'METAL', col); q.poly([(x, y0, z1), (x, y0, z0), (x, y1, z0), (x, y1, z1 - s)], 'METAL', col); q.poly([(-x, y0, z0), (-x, y0, z1), (-x, y1, z1 - s), (-x, y1, z0)], 'METAL', col)
    q.bx(-x - .12, x + .12, y1, y1 + .08, z0 - .12, z1 - s + .25, 'METAL', col); h = win[1]; ya, yb = y1 - .18 - h, y1 - .18; f = lambda y: z1 - s * (y - y0) / (y1 - y0) + .015
    for k in range(n if q.lod < 2 else 1): a, b = -x + .10 + (2 * x - .20) * k / (n if q.lod < 2 else 1) + .04, -x + .10 + (2 * x - .20) * (k + 1) / (n if q.lod < 2 else 1) - .04; q.poly([(a, ya, f(ya)), (b, ya, f(ya)), (b, yb, f(yb)), (a, yb, f(yb))], 'GLASS')
    L = z1 - s - z0; m2 = max(1, round(L / 1.3)) if q.lod < 2 else 1
    for sg in (1, -1):
        for k in range(m2): a, b = z0 + .2 + (L - .35) * k / m2 + .05, z0 + .2 + (L - .35) * (k + 1) / m2 - .05; p = [(sg * (x + .015), ya, b), (sg * (x + .015), ya, a), (sg * (x + .015), yb, a), (sg * (x + .015), yb, b)]; q.poly(p if sg > 0 else p[::-1], 'GLASS')
def name(q, L, t, y, z, h, x, col=DARK): # name on both bows
    if q.lod == 0: q.on('r', x, lambda s: s.text(t, -z, y, h, .02, 'METAL', col)); q.on('l', -x, lambda s: s.text(t, z, y, h, .02, 'METAL', col))
def fishboat(lod): # 8 m day boat
    m = B(lod, 221); d = boat(m, 8.2, 2.3, .4, .75, .75, {0: 12, 1: 6}[lod], col=(.80, .81, .78), bot=(.13, .27, .29), band=(.10, .20, .33), deck=(.33, .42, .42), rake=.9, bul=.40); cabin(m, .72, d, d + 1.75, -1.9, .2, (.80, .80, .77), (1, .62)); m.cyl((0, d + 1.8, -1.2), (0, d + 3.8, -1.2), .035, .025, 5 if lod == 0 else 3, 'METAL', STEEL)
    if lod == 0:
        m.bx(-.45, .45, d, d + .42, 1.0, 1.9, 'METAL', (.55, .57, .55)); m.cyl((.85, d + .5, 1.0), (1.12, d + .5, 1.0), .26, .26, 12, 'METAL', (.45, .46, .44)); m.crate(-.5, d, -3.0, 0, n=2); m.crate(.45, d, -2.95, .1, (.60, .58, .52), 2); m.rope(0, d, 2.5, .28, 3); m.box((0, d + 3.0, -1.2), (.5, .02, .02), 'METAL', STEEL); m.box((0, d + 3.1, -1.2), (.06, .08, .06), 'EMISSIVE', WARM, 60); [m.floats(s * 1.17, .75, z, 1, .16, FLOAT[1]) for s in (-1, 1) for z in (-2.6, -.8, 1.0)]; netheap(m, 0, -3.85 + .6, .45, .3, (.07, .15, .13), d); outboard(m, 0, .55, -4.15); m.bx(-1.0, 1.0, d + 2.35, d + 2.38, -3.6, -1.8, 'SIDING', (.42, .50, .52), 6); [m.cyl((s * .95, d, -3.5), (s * .95, d + 2.35, -3.5), .02, .02, 4, 'GALV') for s in (-1, 1)]; m.tube([V(0, d + 3.7, -1.2), V(0, 1.55, 4.6)], .008, 3, 'METAL', DARK); name(m, 8, '一丸', .52, 1.7, .26, 1.10)
    return m
def trawler(lod): # 18 m: high bow, wheelhouse aft, gallows with net drum
    m = B(lod, 224); HB = (.10, .22, .30); d = boat(m, 18, 5.0, 1.6, 1.5, 1.7, {0: 18, 1: 9, 2: 5}[lod], col=HB, bot=(.30, .09, .06), band=(.76, .76, .72), deck=(.30, .30, .27), rake=1.8, bul=.75, inner=(.70, .71, .68)); W = (.80, .80, .77)
    m.bx(-1.75, 1.75, d, d + 2.2, -3.4, 2.0, 'METAL', W, 0, 'd'); cabin(m, 1.55, d + 2.2, d + 4.3, -2.2, 1.6, W, n=5, win=(1, .8)); m.bx(-.75, .75, d + 4.38, d + 5.6, -2.0, -.9, 'METAL', (.62, .30, .10), 0, 'd') if lod < 2 else None
    k = 8 if lod == 0 else 4
    for x in (-1.9, 1.9): m.cyl((x, d, -7.4), (x, d + 4.2, -7.0), .12, .10, k, 'METAL', (.62, .46, .12), caps=False)
    m.cyl((-2.0, d + 4.2, -7.0), (2.0, d + 4.2, -7.0), .11, .11, k, 'METAL', (.62, .46, .12)); m.cyl((0, d + 4.3, .2), (0, d + 8.6, .2), .12, .06, k, 'METAL', W)
    if lod < 2:
        m.on('r', 1.75, lambda q: [q.poly([(a - .22, d + 1.1, .015), (a + .22, d + 1.1, .015), (a + .22, d + 1.55, .015), (a - .22, d + 1.55, .015)], 'HOUSEWIN', (1, 1, 1), housewin(.44, .45, 5 + int(a * 3)), [(0, 0), (.44, 0), (.44, .45), (0, .45)]) for a in (-1.2, .2, 1.6, 2.8)]); m.on('l', -1.75, lambda q: [q.poly([(a - .22, d + 1.1, .015), (a + .22, d + 1.1, .015), (a + .22, d + 1.55, .015), (a - .22, d + 1.55, .015)], 'HOUSEWIN', (1, 1, 1), housewin(.44, .45, 25 + int(a * 3)), [(0, 0), (.44, 0), (.44, .45), (0, .45)]) for a in (1.2, -.2, -1.6, -2.8)])
        m.cyl((-1.3, d + .8, -5.4), (1.3, d + .8, -5.4), .55, .55, 14 if lod == 0 else 6, 'SIDING', (.08, .16, .14), 6); [m.cyl((x, d + .8, -5.4), (x + .08, d + .8, -5.4), .75, .75, 14 if lod == 0 else 6, 'METAL', (.40, .24, .15)) for x in (-1.42, 1.34)]; m.rail([(-1.7, 1.9), (1.7, 1.9)], .9, d + 2.2, 'METAL', W, 0, .02); m.cyl((0, d, 5.0), (0, d + 5.2, 4.6), .10, .07, k, 'METAL', (.62, .46, .12)); m.cyl((0, d + 1.2, 4.95), (0, d + 4.4, 2.2), .07, .05, k, 'METAL', (.62, .46, .12)); m.tube([V(0, d + 8.4, .2), V(0, 3.55, 9.9)], .015, 3, 'METAL', DARK); m.tube([V(0, d + 8.4, .2), V(0, d + 4.2, -7)], .015, 3, 'METAL', DARK); m.bx(-.9, .9, d + 6.6, d + 6.72, .08, .24, 'METAL', WHITE)
    if lod == 0:
        [m.bx(x - .12, x + .12, d + 4.5, d + 4.7, 1.2, 1.35, 'EMISSIVE', COOL, 90) for x in (-1.2, 1.2)]; m.box((0, d + 4.0, -6.85), (.25, .08, .10), 'EMISSIVE', COOL, 90); [m.crate(-1.0 + k * .8, d, 3.2, m.r.uniform(-.1, .1), [(.12, .24, .36), (.60, .58, .52), (.45, .26, .1)][k % 3], 3) for k in range(3)]; m.cyl((-1.0, d + .35, 6.4), (1.0, d + .35, 6.4), .22, .22, 10, 'METAL', (.40, .42, .40)); netheap(m, 0, -7.9 + .5, 1.2, .5, (.24, .13, .08), d); [tyre_side(m, s * 2.5, 1.0, z) for s in (-1, 1) for z in (-5.5, -2.5, .5, 3)]; m.rope(1.2, d, 5.4, .3, 4); m.ball((1.45, d + 4.75, -.4), .26, 'METAL', WHITE, 0, 10, 6); name(m, 18, '海丸', 2.0, 4.6, .55, 2.36, (.10, .16, .22)); m.tube([V(1.62, d + 3.0 + math.cos(i * PI / 6) * .33, -1.7 + math.sin(i * PI / 6) * .33) for i in range(13)], .06, 5, 'METAL', (.70, .28, .08)); [m.cyl((x, d + 4.38, -1.8), (x, d + 7.4, -1.9), .012, .008, 3, 'METAL', DARK) for x in (-1.3, 1.3)]
    return m
def tyre_side(m, x, y, z): q = B(m.lod); tyre(q, 0, 0, .10); m.add(q, (x, y, z), PI / 2 if x > 0 else -PI / 2)
def squid(lod): # 15 m squid boat: two rows of glass lamps over the whole deck
    m = B(lod, 227); d = boat(m, 15, 3.8, .9, 1.05, 1.2, {0: 15, 1: 8, 2: 4}[lod], col=(.80, .81, .78), bot=(.13, .27, .29), band=(.16, .30, .24), deck=(.33, .42, .42), rake=1.5, bul=.5); W = (.80, .80, .77); cabin(m, 1.1, d, d + 2.3, -4.6, -.6, W, n=4); y = d + 3.4
    for z in (5.0, -5.6): m.cyl((0, d, z), (0, y + (2.4 if z < 0 else .4), z), .08, .05, 6 if lod == 0 else 3, 'METAL', STEEL, caps=False)
    if lod < 2:
        for s in (-1, 1): m.cyl((s * 1.1, y, -5.6), (s * .8, y, 5.0), .025, .025, 4 if lod == 0 else 3, 'METAL', STEEL, caps=False)
        [m.cyl((-1.1 + .3 * (z > 0), y, z), (1.1 - .3 * (z > 0), y, z), .03, .03, 4, 'METAL', STEEL, caps=False) for z in (-5.6, 5.0)]
        n = 15 if lod == 0 else 8
        for s in (-1, 1):
            for k in range(n):
                t = (k + .5) / n; x, z = s * (1.1 - .3 * t), -5.6 + 10.6 * t
                if lod == 0: m.ball((x, y - .30, z), .125, 'EMISSIVE', (.92, .98, 1), 100, 7, 5, 1.35); m.cyl((x, y - .16, z), (x, y, z), .05, .04, 5, 'METAL', DARK, caps=False)
                else: m.box((x, y - .28, z), (.10, .15, .18), 'EMISSIVE', (.92, .98, 1), 100)
    else: [m.box((s * .95, y - .28, -.3), (.06, .10, 5.2), 'EMISSIVE', (.92, .98, 1), 80) for s in (-1, 1)]
    if lod == 0:
        for s in (-1, 1): # jigging drums along the rails
            for z in (-5.2, 1.0, 2.6, 4.0): m.cyl((s * 1.35, d + .9, z - .3), (s * 1.35, d + .9, z + .3), .2, .2, 8, 'METAL', (.42, .46, .46)); m.bx(s * 1.35 - .05, s * 1.35 + .05, d, d + .9, z - .05, z + .05, 'METAL', STEEL); m.tube([V(s * 1.4, d + .95, z), V(s * 2.5, d + 1.1, z)], .03, 4, 'METAL', STEEL)
        m.crate(0, d, 2.2, 0, (.60, .58, .52), 4); m.crate(.1, d, 3.4, .1, n=3); name(m, 15, '二丸', 1.0, 3.6, .42, 1.80); m.rope(0, d, 5.8); m.ball((0, d + 2.6, -2.4), .22, 'METAL', WHITE, 0, 8, 6)
    return m
def yacht(lod): # 11 m sloop at its mooring, sail under a blue cover
    m = B(lod, 231); d = boat(m, 11, 3.3, .45, 1.0, .35, {0: 14, 1: 6, 2: 4}[lod], col=(.86, .86, .84), bot=(.08, .13, .22), band=(.10, .16, .28), deck=(.62, .50, .36), stern=.72, rake=1.2, bul=.06, inner=(.86, .86, .84), full=1.9, wood=False); W = (.86, .86, .84)
    m.bx(-.16, .16, -2.2, -.4, -.9, .9, 'METAL', (.08, .13, .22)) if lod == 0 else None
    P = [(-2.0, .95, .36), (0, 1.0, .42), (2.2, .62, .20)]
    for (za, wa, ha), (zb, wb, hb) in zip(P, P[1:]): # coach roof
        for s in (1, -1): p = [(s * wa, d, za), (s * wb, d, zb), (s * wb * .86, d + hb, zb), (s * wa * .86, d + ha, za)]; m.poly(p if s < 0 else p[::-1], 'METAL', W); g = [V(*p[0]).lerp(V(*p[3]), t).lerp(V(*p[1]).lerp(V(*p[2]), t), u) + V(s * .012, .004, 0) for u, t in ((.12, .35), (.88, .35), (.88, .78), (.12, .78))]; m.poly(g if s < 0 else g[::-1], 'GLASS')
        m.poly([(-wa * .86, d + ha, za), (wa * .86, d + ha, za), (wb * .86, d + hb, zb), (-wb * .86, d + hb, zb)], 'METAL', W)
    m.poly([(-.62, d, 2.2), (.62, d, 2.2), (.53, d + .2, 2.2), (-.53, d + .2, 2.2)], 'METAL', W); m.poly([(.95, d, -2.0), (-.95, d, -2.0), (-.82, d + .36, -2.0), (.82, d + .36, -2.0)], 'METAL', W); k = 7 if lod == 0 else 3
    m.cyl((0, d, .8), (0, 14.2, .7), .085, .06, k, 'METAL', (.72, .73, .73)); m.cyl((0, d + 1.05, .7), (0, d + 1.15, -3.5), .06, .06, k, 'METAL', (.72, .73, .73)); m.cyl((0, d + 1.24, .5), (0, d + 1.28, -3.4), .17, .10, k, 'SIDING', (.10, .17, .30), 6)
    if lod < 2:
        [m.tube([V(0, 14.1, .7), V(*p)], .009, 3, 'METAL', STEEL) for p in ((0, 1.5, 6.4), (0, 1.1, -5.4), (1.45, 1.05, .5), (-1.45, 1.05, .5))]; [m.cyl((-1.0, y, .72), (1.0, y, .72), .02, .02, 4, 'METAL', STEEL) for y in (6.3, 10.2)]; m.cyl((0, 1.7, 6.2), (0, 12.8, 1.2), .05, .03, k, 'SIDING', (.80, .80, .76), 6)
    if lod == 0:
        m.bx(-.9, .9, d - .02, d + .015, -4.6, -2.1, 'WOOD', (.46, .34, .23)); [m.bx(s * .72 - .16, s * .72 + .16, d, d + .30, -4.4, -2.2, 'METAL', W) for s in (-1, 1)]; m.tube([V(math.cos(i * PI / 6) * .36, d + .85 + math.sin(i * PI / 6) * .36, -4.0) for i in range(13)], .015, 4, 'METAL', STEEL); m.cyl((0, d, -3.95), (0, d + .85, -3.98), .06, .04, 6, 'METAL', W); m.rail([(-1.12, -5.1), (-1.5, -2), (-1.55, 1), (-.95, 3.6), (0, 5.7), (.95, 3.6), (1.55, 1), (1.5, -2), (1.12, -5.1)], .6, d + .10, 'METAL', STEEL, 0, .010, posts=1.8)
    return m
def rowboat(lod): # old wooden rowing boat
    m = B(lod, 234); boat(m, 4.3, 1.45, .18, .40, .28, {0: 10, 1: 5}[lod], col=(.34, .42, .42), bot=(.24, .22, .19), band=(.62, .60, .53), deck=(.40, .33, .26), rake=.4, bul=.36, inner=(.42, .36, .29), wood=True, mat='WOOD')
    [m.bx(-.64, .64, .28, .325, z - .13, z + .13, 'WOOD', PALE) for z in (-1.1, .2)]
    if lod == 0:
        for s in (-1, 1): m.cyl((s * .40, .36, -1.5), (s * .28, .40, 1.0), .022, .022, 6, 'WOOD', PALE); m.bx(s * .27 - .07, s * .27 + .07, .39, .41, 1.0, 1.55, 'WOOD', PALE); m.cyl((s * .70, .36, -.1), (s * .70, .52, -.1), .02, .02, 5, 'METAL', DARK)
        m.rope(0, .07, 1.2, .16, 3); [m.box((0, .065 + .0, -1.7 + k * .28), (.36, .012, .10), 'WOOD', (.46, .38, .30)) for k in range(9)]; m.cyl((-.2, .07, -1.6), (-.2, .30, -1.6), .10, .13, 9, 'METAL', (.30, .36, .42))
    return m
def boardrack(lod): # rack with surfboards and a jet-ski on its trolley
    m = B(lod, 237); [m.bx(x - .05, x + .05, 0, 1.75, z - .05, z + .05, 'WOOD', OLD) for x in (-3.0, -.1) for z in ((-.5, .15) if lod == 0 else (.15,))]; [m.bx(-3.1, 0, y, y + .08, .10, .20, 'WOOD', OLD) for y in (.35, 1.55)]; [m.bx(-3.1, 0, y, y + .08, -.55, -.45, 'WOOD', OLD) for y in (.35, 1.55) if lod == 0]
    for k, c in enumerate(((.76, .74, .66), (.17, .34, .38), (.66, .52, .20), (.62, .27, .14), (.78, .79, .77), (.24, .28, .36))): m.surf(-2.7 + k * .46, .02, .36, 2.05 + .13 * (k * 5 % 4), .23, .15, col=c, band=(.75, .75, .7) if k & 1 else (.12, .20, .30))
    q = B(lod); boat(q, 3.0, 1.1, .16, .30, .22, {0: 8, 1: 4}[lod], col=(.78, .78, .75), bot=(.05, .05, .055), band=(.10, .28, .36), deck=(.06, .06, .065), stern=.85, rake=.35, bul=.02, full=2.0); q.bx(-.21, .21, .28, .62, -1.1, .15, 'RUBBER', DARK, 1); q.mesh([(-.34, .3, .1), (.34, .3, .1), (.20, .82, .22), (-.20, .82, .22), (-.24, .38, 1.15), (.24, .38, 1.15)], [(1, 0, 3, 2), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)], 'METAL', (.10, .28, .36), 0, False); q.cyl((-.38, .86, .15), (.38, .86, .15), .022, .022, 5, 'METAL', DARK)
    m.add(q, (1.7, .48, .1), .25)
    for z in (-.7, .7) if lod == 0 else (): m.bx(1.7 - .45 + z * .24, 1.7 + .45 + z * .24, .24, .32, .1 + z - .05, .1 + z + .05, 'METAL', STEEL)
    for s in (-1, 1): m.cyl((1.7 + s * .56, .26, -.1), (1.7 + s * .70, .26, -.12), .26, .26, 12 if lod == 0 else 5, 'RUBBER', (1, 1, 1), 1)
    m.cyl((1.7 - .1, .28, -1.0), (1.7 + .35, .28, 1.8), .035, .035, 5 if lod == 0 else 3, 'METAL', STEEL); return m
def buoy(lod): # channel buoy with cage, lamp and top mark
    m = B(lod, 240); c = (.52, .13, .07); n = 16 if lod == 0 else 7; m.cyl((0, -.7, 0), (0, .15, 0), 1.0, 1.15, n, 'METAL', (.22, .09, .05)); m.cyl((0, .15, 0), (0, .55, 0), 1.15, 1.0, n, 'METAL', c); [m.cyl((math.cos(a) * .75, .5, math.sin(a) * .75), (math.cos(a) * .28, 3.1, math.sin(a) * .28), .05, .04, 5 if lod == 0 else 3, 'METAL', c) for a in (.4, 1.97, 3.54, 5.11)]
    [m.cyl((0, y, 0), (0, y + .06, 0), r, r, n, 'METAL', c) for y, r in ((3.08, .42), (1.75, .58))]; m.cyl((0, 3.14, 0), (0, 3.42, 0), .13, .13, 8 if lod == 0 else 4, 'EMISSIVE', (1, .12, .06), 90); m.cyl((0, 3.42, 0), (0, 3.95, 0), .03, .03, 4, 'METAL', DARK); m.cyl((0, 3.8, 0), (0, 4.25, 0), .24, .24, 10 if lod == 0 else 5, 'METAL', c)
    if lod == 0: m.bx(-.32, .32, 1.95, 2.6, -.03, .03, 'METAL', (.8, .8, .76)); m.on('f', .03, lambda q: q.text('二', 0, 2.27, .42)); m.tube([V(math.cos(i * PI / 8) * 1.13, .30, math.sin(i * PI / 8) * 1.13) for i in range(17)], .06, 5, 'RUBBER', (1, 1, 1), 1)
    return m
def loungers(lod): # parasol with two loungers, table and cool box
    m = B(lod, 243); m.shade(0, -.2, -.3, 1.45, 2.65, (.74, .72, .64), (.22, .37, .42), 10 if lod == 0 else 6, .12)
    for s in (-1, 1):
        q = B(lod); T = (.50, .40, .30); q.bx(-.31, .31, .26, .31, -.35, 1.05, 'WOOD', T); a = B(lod); a.bx(-.31, .31, 0, .05, -.75, 0, 'WOOD', T); a.bx(-.27, .27, .055, .11, -.72, 0, 'SIDING', (.76, .75, .70), 6); sn, cs = math.sin(.7), math.cos(.7); a.v = [V(p.x, p.y * cs - p.z * sn + .27, p.z * cs + p.y * sn - .34) for p in a.v]; q.add(a); q.bx(-.27, .27, .315, .37, -.32, 1.02, 'SIDING', (.76, .75, .70), 6)
        if lod == 0: [q.bx(x - .025, x + .025, -.05, .26, z - .03, z + .03, 'WOOD', T) for x in (-.26, .26) for z in (-.3, .95)]; q.bx(-.2, .2, .372, .39, .25, .85, 'SIDING', CLOTH[1 if s > 0 else 2], 6)
        m.add(q, (s * .85, 0, .1), -s * .06)
    m.bx(-.18, .18, .36, .40, .28, .62, 'WOOD', TEAK); [m.bx(x - .02, x + .02, -.05, .36, z - .02, z + .02, 'WOOD', TEAK) for x in (-.15, .15) for z in (.32, .58)] if lod == 0 else None; m.bx(1.42, 1.86, 0, .30, -.6, -.28, 'METAL', (.16, .32, .42)); m.bx(1.40, 1.88, .30, .38, -.62, -.26, 'METAL', (.76, .76, .73)); return m
def volley(lod): # beach volleyball court net, posts, lines
    m = B(lod, 246)
    for x in (-4.7, 4.7): m.cyl((x, -.6, 0), (x, 2.55, 0), .06, .06, 8 if lod == 0 else 4, 'METAL', (.24, .36, .42)); [m.tube([V(x, 2.5, 0), V(x * 1.28, 0, s)], .01, 3, 'METAL', DARK) for s in (-1.0, 1.0)]
    [m.two([(-4.5, y, 0), (4.5, y, 0), (4.5, y + .07, 0), (-4.5, y + .07, 0)], 'SIDING', (.72, .56, .18), 6) for y in (1.46, 2.38)]
    if lod == 0:
        for k in range(1, 45): m.cyl((-4.5 + k * .2, 1.5, 0), (-4.5 + k * .2, 2.4, 0), .005, .005, 3, 'METAL', DARK, caps=False)
        for k in range(1, 5): m.cyl((-4.5, 1.5 + k * .18, 0), (4.5, 1.5 + k * .18, 0), .005, .005, 3, 'METAL', DARK, caps=False)
        [m.tube([V(s * 4.7, y, 0), V(s * 4.5, y, 0)], .008, 3, 'METAL', DARK) for s in (-1, 1) for y in (1.5, 2.42)]; m.ball((2.1, .11, 1.6), .11, 'METAL', (.72, .68, .52), 0, 10, 7)
    [m.bx(a, b, .0, .02, c, d, 'SIDING', (.20, .34, .46), 6, 'd') for a, b, c, d in ((-4, 4, 7.95, 8), (-4, 4, -8, -7.95), (-4, -3.95, -7.95, 7.95), (3.95, 4, -7.95, 7.95))]; return m
def fishrack(lod): # squid and fish drying on lines
    m = B(lod, 249)
    for x in (-2.2, 2.2): [m.cyl((x, 0, s * .75), (x, 1.95, -s * .08), .045, .04, 6 if lod == 0 else 3, 'WOOD', OLD) for s in (-1, 1)]
    for y, z in ((1.85, 0), (1.35, .30), (1.35, -.30)): m.cyl((-2.45, y, z), (2.45, y, z), .03, .03, 5 if lod == 0 else 3, 'WOOD', PALE)
    n = 15 if lod == 0 else 6
    for y, z in ((1.85, 0), (1.35, .30), (1.35, -.30)):
        for k in range(n):
            if lod == 0 and m.r.random() < .12: continue
            x = -2.0 + 4.0 * k / (n - 1); w = m.r.uniform(.07, .11) if lod == 0 else .22; h = m.r.uniform(.32, .44) if lod == 0 else .36; c = m.r.uniform(.8, 1.1); C = tuple(q * c for q in (.62, .47, .33)); g = m.r.uniform(-.05, .05) if lod == 0 else 0; m.two([(x - w * .3, y - h, z + g), (x + w * .3, y - h, z + g), (x + w, y - h * .35, z + g * .3), (x + w * .2, y - .01, z), (x - w * .2, y - .01, z), (x - w, y - h * .35, z + g * .3)] if lod == 0 else [(x - w, y - h, z), (x + w, y - h, z), (x + w, y, z), (x - w, y, z)], 'SIDING', C, 6)
    return m
def pots(lod): # lobster pots, glass floats and rope
    m = B(lod, 252)
    def pot(x, y, z, a):
        q = B(lod); C = (.16, .20, .16); r, L = .30, .42; k = 6 if lod == 0 else 4; arc = [(math.cos(PI * i / k) * r, .06 + math.sin(PI * i / k) * r * 1.25) for i in range(k + 1)]
        if lod == 0:
            [q.tube([V(z, b, a) for a, b in arc], .016, 4, 'WOOD', OLD) for z in (-L, 0, L)]; [q.bx(-L, L, b - .012, b + .012, a - .012, a + .012, 'WOOD', OLD) for a, b in arc]; q.bx(-L - .03, L + .03, 0, .05, -r - .02, r + .02, 'WOOD', OLD); [q.cyl((-L, arc[i][1], arc[i][0]), (L, arc[i + 1][1], arc[i + 1][0]), .008, .008, 3, 'SIDING', C, 6, False) for i in range(k)]
        s = .93
        for (a, b), (c, d) in zip(arc, arc[1:]): q.poly([(-L * s, b * s, a * s), (L * s, b * s, a * s), (L * s, d * s, c * s), (-L * s, d * s, c * s)], 'SIDING', (.09, .11, .09) if lod == 0 else (.20, .18, .14), 6)
        for X, o in ((-L * s, 1), (L * s, -1)): q.poly([(X, b * s, a * s) for a, b in arc][::-o], 'SIDING', (.09, .11, .09) if lod == 0 else (.20, .18, .14), 6)
        m.add(q, (x, y, z), a)
    for p in ((-1.1, 0, 0, .05), (-.15, 0, .06, -.08), (.85, 0, -.05, .1), (-.65, .44, .02, -.05), (.35, .44, 0, .12)) + (((-.15, .88, 0, .02),) if lod == 0 else ()): pot(*p)
    [m.ball((x, r * .9, z), r, 'METAL', c, 0, 8 if lod == 0 else 4, 5 if lod == 0 else 3) for x, z, r, c in ((1.6, .15, .19, FLOAT[1]), (1.85, -.22, .16, FLOAT[2]), (1.5, -.3, .17, FLOAT[0]), (-1.75, .3, .2, (.13, .30, .27)))]; m.rope(-1.75, 0, -.25, .28, 4); return m
def heap(lod): m = B(lod, 255); netheap(m, 0, 0, 1.6, .95, (.055, .10, .085)); netheap(m, 1.6, .5, .9, .55, (.13, .09, .065), seed=9); m.crate(-1.9, 0, .9, .4, n=2); return m
def boatcrane(lod): # small slewing crane on a quay post, 6 m jib
    m = B(lod, 258); Y = (.60, .45, .12); n = 14 if lod == 0 else 6; m.cyl((0, -.5, 0), (0, .35, 0), .85, .85, n, 'CONCRETE', CON); m.cyl((0, .35, 0), (0, 4.4, 0), .30, .26, n, 'METAL', Y); m.cyl((0, 4.4, 0), (0, 4.8, 0), .42, .42, n, 'METAL', (.36, .37, .37)); m.bx(-.16, .16, 4.8, 5.15, -1.6, 6.0, 'METAL', Y); m.bx(-.45, .45, 4.75, 5.55, -2.2, -1.3, 'METAL', (.36, .37, .37)); m.cyl((0, 5.1, .3), (0, 6.6, -.1), .09, .07, 6 if lod == 0 else 3, 'METAL', Y); m.tube([V(0, 6.55, -.1), V(0, 5.15, 5.4)], .03, 4 if lod == 0 else 3, 'METAL', DARK); m.tube([V(0, 6.55, -.1), V(0, 5.5, -1.7)], .03, 4 if lod == 0 else 3, 'METAL', DARK); m.tube([V(0, 4.8, 4.9), V(0, 2.4, 4.9)], .02, 3, 'METAL', DARK); m.box((0, 4.72, 4.9), (.2, .1, .25), 'METAL', (.36, .37, .37)); m.box((0, 2.3, 4.9), (.09, .16, .07), 'METAL', Y)
    if lod == 0: m.tube([V(0, 2.15, 4.9), V(0, 1.95, 4.9), V(.12, 1.88, 4.9), V(.16, 2.0, 4.9)], .025, 5, 'METAL', DARK); [m.cyl((-.05, .7 + k * .32, .34), (.35, .7 + k * .32, .34), .015, .015, 4, 'METAL', DARK) for k in range(11)]; [m.cyl((x, .6, .34), (x, 4.2, .34), .018, .018, 4, 'METAL', DARK) for x in (-.05, .35)]; m.bx(-.22, .22, 1.0, 1.65, -.52, -.28, 'METAL', (.62, .63, .60)); m.bx(-.165, -.16, 4.85, 5.1, 1.5, 4.5, 'METAL', WHITE); [m.cyl((math.cos(a) * .62, .35, math.sin(a) * .62), (math.cos(a) * .62, .45, math.sin(a) * .62), .05, .05, 6, 'METAL', DARK) for a in (0, 1.05, 2.1, 3.14, 4.19, 5.24)]
    return m
def seastairs(lod): # steps through a sea wall, 6 m long piece: promenade at y = 0 behind (-z), beach 2.4 m lower in front
    m = B(lod, 261); C = (.55, .54, .50)
    for a, b in ((-3, -1.3), (1.3, 3)): m.bx(a, b, -4, 0, -1.6, -1.0, 'CONCRETE', C, 0, 'd'); m.bx(a, b, 0, .85, -1.45, -1.15, 'CONCRETE', C, 0, 'd'); m.bx(a if a < 0 else a - .04, b + (.04 if a < 0 else 0), .85, .95, -1.52, -1.08, 'CONCRETE', (.62, .61, .57))
    n = 13 if lod == 0 else 6
    for k in range(n): y = -2.4 * k / n; z = -1.6 + 4.2 * k / n; m.bx(-1.3, 1.3, y - 2.4 / n - .7, y, z, z + 4.2 / n + (.0 if k < n - 1 else .4), 'CONCRETE', C, 0, 'db')
    for x in (-1.45, 1.45): m.poly([(x + .15, -4, 3.0), (x + .15, -4, -1.0), (x + .15, .12, -1.0), (x + .15, -2.2, 3.0)], 'CONCRETE', C); m.poly([(x - .15, -4, -1.0), (x - .15, -4, 3.0), (x - .15, -2.2, 3.0), (x - .15, .12, -1.0)], 'CONCRETE', C); m.poly([(x - .15, .12, -1.0), (x - .15, -2.2, 3.0), (x + .15, -2.2, 3.0), (x + .15, .12, -1.0)], 'CONCRETE', (.62, .61, .57)); m.poly([(x - .15, -4, 3.0), (x + .15, -4, 3.0), (x + .15, -2.2, 3.0), (x - .15, -2.2, 3.0)], 'CONCRETE', C)
    k = 6 if lod == 0 else 3; m.tube([V(-1.45, .95, -1.0), V(-1.45, -1.35, 2.9)], .03, k, 'METAL', STEEL); [m.cyl((-1.45, .1 - 2.32 * t, -1.0 + 4 * t), (-1.45, .93 - 2.32 * t, -1.0 + 4 * t), .025, .025, k, 'METAL', STEEL, caps=False) for t in (.03, .35, .67, .97)]; return m
def shower(lod): # two-headed beach shower on a slab
    m = B(lod, 264); m.bx(-1.1, 1.1, -.3, .10, -1.1, 1.1, 'STONE', (.60, .58, .53), 2, 'd'); m.bx(-.14, .14, .10, 2.35, -.14, .14, 'SIDING', (.26, .42, .45), 5); m.bx(-.18, .18, 2.35, 2.42, -.18, .18, 'CONCRETE', (.7, .7, .67)); k = 7 if lod == 0 else 3
    for s in (-1, 1): m.tube([V(0, 2.15, s * .12), V(0, 2.28, s * .40), V(0, 2.22, s * .62)], .022, k, 'METAL', STEEL); m.cyl((0, 2.22, s * .62), (0, 2.14, s * .66), .03, .10, k + 1, 'METAL', STEEL); m.cyl((0, 1.1, s * .14), (0, 1.1, s * .20), .05, .05, k, 'METAL', STEEL)
    if lod == 0: m.tube([V(.12, .62, 0), V(.24, .64, 0), V(.27, .52, 0)], .02, 6, 'METAL', STEEL); m.bx(-.5, .5, .101, .112, -.5, .5, 'METAL', (.28, .29, .29)); m.bx(-1.0, -.7, .10, .5, -.9, .9, 'WOOD', PALE)
    return m
def vendhut(lod): # tin-roofed shelter with drink machines and a bench
    m = B(lod, 267); m.bx(-2.1, 2.1, -.5, .10, -.8, .9, 'CONCRETE', CON, 0, 'd'); [m.bx(x - .05, x + .05, .1, 2.4 if z < 0 else 2.62, z - .05, z + .05, 'WOOD', OLD) for x in (-2.0, 2.0) for z in (-.68, .72)]; m.poly([(-2.0, .1, -.66), (2.0, .1, -.66), (2.0, 2.3, -.66), (-2.0, 2.3, -.66)], 'SIDING', OLD, 2); m.poly([(2.0, .1, -.70), (-2.0, .1, -.70), (-2.0, 2.3, -.70), (2.0, 2.3, -.70)], 'SIDING', OLD, 2)
    m.poly([(-2.3, 2.72, 1.15), (2.3, 2.72, 1.15), (2.3, 2.38, -1.0), (-2.3, 2.38, -1.0)], 'RUST', (.40, .24, .16), 1); m.poly([(-2.3, 2.34, -1.0), (2.3, 2.34, -1.0), (2.3, 2.68, 1.15), (-2.3, 2.68, 1.15)], 'RUST', (.28, .17, .12), 1); m.bx(-2.3, 2.3, 2.66, 2.73, 1.14, 1.17, 'WOOD', OLD)
    for x, c, p in ((-1.3, (.66, .67, .67), 0), (-.2, (.50, .07, .05), 1)): v = A.vending(c, p); m.add(v, (x, .1, -.22))
    m.bx(.7, 1.85, .50, .56, -.5, -.1, 'WOOD', TEAK); [m.bx(x, x + .06, .1, .5, -.48, -.12, 'METAL', DARK) for x in (.8, 1.7)]; m.cyl((.62, .1, .3), (.62, .82, .3), .2, .22, 10 if lod == 0 else 5, 'METAL', (.22, .33, .38)); 
    if lod == 0: m.bx(-.3, .3, 2.40, 2.44, .2, .3, 'EMISSIVE', COOL, 70); [m.bx(-2.0, 2.0, y, y + .07, -.65, -.6, 'WOOD', OLD) for y in (.5, 1.9)]; m.floats(1.95, 2.0, .80, 4)
    return m
def sharktower(lod): # look-out: high chair hut on four raked legs with ladder and flag
    m = B(lod, 270); k = 7 if lod == 0 else 4; h = 4.2; [m.cyl((sx * 1.5, -.8, sz * 1.5), (sx * .95, h, sz * .95), .10, .09, k, 'WOOD', OLD) for sx in (-1, 1) for sz in (-1, 1)]; m.bx(-1.25, 1.25, h, h + .12, -1.25, 1.25, 'WOOD', PALE); W = (.76, .76, .72)
    for a in (0, PI / 2, PI, -PI / 2): q = B(lod); [q.cyl((-1.33, 1.0, 1.33), (1.10, 3.0, 1.10), .035, .035, 4 if lod == 0 else 3, 'WOOD', OLD, caps=False), q.cyl((1.33, 1.0, 1.33), (-1.10, 3.0, 1.10), .035, .035, 4 if lod == 0 else 3, 'WOOD', OLD, caps=False)]; m.add(q, rot=a)
    [m.bx(x - .05, x + .05, h + .12, h + 2.3, z - .05, z + .05, 'WOOD', W) for x in (-1.15, 1.15) for z in (-1.15, 1.15)]; [m.bx(a, b, h + .12, h + 1.0, c, d, 'SIDING', (.60, .24, .14), 6) for a, b, c, d in ((-1.15, 1.15, 1.10, 1.15), (-1.15, -1.10, -1.1, 1.1), (1.10, 1.15, -1.1, 1.1))]
    t = V(0, h + 3.1, 0); e = [V(x, h + 2.25, z) for x, z in ((-1.5, 1.5), (1.5, 1.5), (1.5, -1.5), (-1.5, -1.5))]; [m.poly([e[i], e[(i + 1) % 4], t], 'SIDING', (.42, .44, .42), 4) for i in range(4)]; m.poly([p - V(0, .03, 0) for p in e[::-1]], 'WOOD', PALE)
    [m.cyl((x, 0, -2.4), (x, h + .8, -1.25), .04, .04, k, 'WOOD', PALE) for x in (-.3, .3)]; [m.cyl((-.3, .3 + i * .33, -2.33 + i * .079), (.3, .3 + i * .33, -2.33 + i * .079), .022, .022, 4, 'WOOD', PALE, caps=False) for i in range(12 if lod == 0 else 0)]
    m.cyl((0, h + 3.0, 0), (0, h + 4.9, 0), .03, .02, 5 if lod == 0 else 3, 'METAL', STEEL); q = B(lod, 5); flag(q, 1.0, .65, [(.60, .12, .07), (.66, .54, .16)]); m.add(q, (0, h + 4.15, 0), -.5); m.cyl((.7, h + 1.0, 1.2), (.7, h + 1.1, 1.75), .06, .22, 8 if lod == 0 else 4, 'METAL', W); return m
def flags(lod): # five poles bent by the wind, with torn banners
    m = B(lod, 273); C = [(.17, .30, .40), (.72, .71, .66), (.56, .20, .11), (.72, .71, .66), (.60, .48, .20)]
    for i in range(5):
        x = -8 + i * 4; h = 6.0 + .35 * math.sin(i * 2.3); b = .55 + .18 * math.sin(i * 1.7); n = 5 if lod == 0 else 2; P = [V(x + b * (t / n) ** 2, h * t / n, 0) for t in range(n + 1)]; P[0].y = -.4; m.tube(P, .045, 6 if lod == 0 else 3, 'METAL', (.72, .73, .71)); q = B(lod, 5); c = C[i]; flag(q, .85, 3.0, [c] if lod else [c, c, c], .12, 5); m.add(q, (x + b * .62, h * .46, .05), -.15 + .06 * i)
    return m
def ferry(lod): # 45 m car ferry: bow visor, two passenger decks, bridge forward, funnel aft
    m = B(lod, 281); W = (.82, .83, .81); G = (.10, .30, .36); n = {0: 26, 1: 12, 2: 7}[lod]; boat(m, 45, 11, 2.2, 3.6, 1.6, n, col=W, bot=(.26, .08, .05), band=G, deck=(.22, .30, .28), stern=.92, rake=2.6, bul=.9, inner=W, full=3.4); d = 2.7
    H = [(-20.5, 12.0, 5.2, d, 5.6), (-16.5, 11.0, 5.05, 5.6, 8.3)]
    for z0, z1, x, y0, y1 in H:
        A.walls(m, -x, x, z0, z1, y0, y1, 0, W, 'METAL'); m.poly([(-x, y1, z1), (x, y1, z1), (x, y1, z0), (-x, y1, z0)], 'METAL', (.24, .33, .30))
        def side(q, g):
            L = z1 - z0; k = int(L / 2.0)
            for i in range(k if lod < 2 else 0): a = -g * (z0 + (i + .5) * L / k); q.poly([(a - .75, y0 + 1.15, .02), (a + .75, y0 + 1.15, .02), (a + .75, y0 + 2.0, .02), (a - .75, y0 + 2.0, .02)], 'HOUSEWIN', (1, 1, 1), housewin(1.5, .85, i * 7 + int(y0) + 3), [(0, 0), (1.5, 0), (1.5, .85), (0, .85)])
            if lod == 2: a, b = sorted((-g * (z0 + .6), -g * (z1 - .6))); q.poly([(a, y0 + 1.15, .03), (b, y0 + 1.15, .03), (b, y0 + 2.0, .03), (a, y0 + 2.0, .03)], 'GLASS')
        m.on('r', x, lambda q: side(q, 1)); m.on('l', -x, lambda q: side(q, -1))
    m.bx(-4.95, 4.95, d + .1, 5.2, -22.3, -20.5, 'METAL', (.05, .055, .06), 0, 'fu') if lod == 2 else m.on('b', -20.5, lambda q: (q.poly([(-4.2, d + .05, .02), (4.2, d + .05, .02), (4.2, 5.2, .02), (-4.2, 5.2, .02)], 'METAL', (.03, .032, .035)), [q.bx(a, a + .3, d, 5.4, .02, .14, 'METAL', (.60, .46, .12)) for a in (-4.4, 4.1)])) # vehicle deck opening
    cabin(m, 4.6, 8.3, 10.9, 4.5, 10.2, W, win=(1, 1.0), n=9); m.bx(-6.0, 6.0, 8.3, 8.42, 6.6, 9.4, 'METAL', W); [m.bx(s * 5.5 - .5, s * 5.5 + .5, 8.4, 9.4, 9.0, 9.4, 'METAL', W) for s in (-1, 1)]; f = {0: 20, 1: 8, 2: 5}[lod]
    m.cyl((0, 8.3, -10), (0, 12.6, -10.8), 1.5, 1.25, f, 'METAL', G); m.cyl((0, 11.2, -10.54), (0, 12.0, -10.69), 1.40, 1.345, f, 'METAL', W); m.cyl((0, 12.6, -10.8), (0, 12.75, -10.83), 1.3, 1.3, f, 'METAL', DARK); m.cyl((0, 10.98, 6.0), (0, 16.2, 5.6), .20, .10, 8 if lod == 0 else 4, 'METAL', W)
    if lod < 2:
        w = .035; R = lambda P, y: m.rail(P, 1.05, y, 'METAL', W, 0, .028, posts=2.2); R([(-5.0, 12.0), (-5.0, 11.2), (5.0, 11.2), (5.0, 12.0)][1:3], 5.6); R([(5.15, 11.4), (5.15, -20.4), (-5.15, -20.4), (-5.15, 11.4)], 5.6); R([(5.0, 4.3), (5.0, -16.4), (-5.0, -16.4), (-5.0, 4.3)], 8.3); [m.cyl((-1.6 + e, y, 5.8), (1.6 - e, y, 5.8), .05, .05, 4, 'METAL', W) for y, e in ((14.2, 0), (15.3, .6))]
        for s in (-1, 1): # lifeboats and their davits
            for z in (-4.0,):
                q = B(1 if lod else 0); boat(q, 5.6, 1.9, .55, .45, .3, {0: 8, 1: 4}[lod], col=(.62, .28, .09), bot=(.62, .28, .09), band=(.62, .28, .09), deck=(.62, .28, .09), stern=.4, rake=.3, bul=.02, inner=(.62, .28, .09)); q.ball((0, .40, 0), .85, 'METAL', (.62, .28, .09), 0, 8 if lod == 0 else 5, 4, .6); m.add(q, (s * 5.3, 9.6, z)); [m.tube([V(s * 4.6, 8.3, z + e), V(s * 4.7, 10.9, z + e), V(s * 5.3, 11.1, z + e), V(s * 5.3, 10.1, z + e)], .07, 5 if lod == 0 else 3, 'METAL', W) for e in (-1.9, 1.9)]
        [m.cyl((s * 3.6, 9.0, z), (s * 3.6, 9.0, z + 1.3), .32, .32, 10 if lod == 0 else 5, 'METAL', WHITE) for s in (-1, 1) for z in (-14.5, -12.6)]
        m.on('r', 5.05, lambda q: q.bx(-10.9, 16.4, 5.75, 5.95, .0, .03, 'METAL', G)); m.on('l', -5.05, lambda q: q.bx(-16.4, 10.9, 5.75, 5.95, .0, .03, 'METAL', G)); m.bx(-1.3, 1.3, 4.1, 4.9, 15.0, 16.4, 'METAL', (.42, .43, .40)) ; m.ball((1.3, 11.5, 6.8), .55, 'METAL', WHITE, 0, 12 if lod == 0 else 6, 7 if lod == 0 else 4)
    if lod == 0:
        for z in (-15, -13, -2, 0, 2): [m.bx(x - .9, x + .9, 8.72, 8.78, z - .22, z + .22, 'WOOD', TEAK) for x in (-2.4, 2.4)]; [m.bx(x + a - .04, x + a + .04, 8.3, 8.72, z - .2, z + .2, 'METAL', W) for x in (-2.4, 2.4) for a in (-.7, .7)]
        m.stairs(-1, 0, -19.6, 5.6, -16.6, 8.3, 'METAL', (.5, .52, .5), 0, True); [m.box((s * 5.12, 4.9, z), (.10, .08, .22), 'EMISSIVE', WARM, 70) for s in (-1, 1) for z in range(-18, 12, 6)]; name(m, 45, '海丸', 2.9, 13.5, 1.0, 4.9 + .28, G); [m.cyl((x, 10.98, 7.5), (x, 13.6, 7.4), .02, .01, 4, 'METAL', DARK) for x in (-3.4, -2.6, 3.0)]; [m.tube([V(s * 4.62, 9.3 + math.cos(i * PI / 5) * .36, 5.6 + math.sin(i * PI / 5) * .36) for i in range(11)], .07, 5, 'METAL', (.66, .26, .08)) for s in (-1, 1)]
        m.bx(-2.6, 2.6, 6.0, 7.6, 11.02, 11.04, 'GLASS'); [m.bx(x - .05, x + .05, 6.0, 7.6, 11.02, 11.09, 'METAL', W) for x in (-1.3, 0, 1.3)]
    return m
def container(lod): # 160 m ship on the horizon
    m = B(lod, 284); r = random.Random(7); HB = (.13, .17, .23); n = {0: 26, 1: 14, 2: 8}[lod]; boat(m, 160, 26, 7, 9, 4, n, col=HB, bot=(.30, .09, .06), band=HB, deck=(.24, .15, .12), stern=.90, rake=7, bul=1.0, inner=HB, full=3.6); d = 8.2
    CC = [(.36, .13, .08), (.13, .22, .33), (.15, .27, .22), (.46, .30, .12), (.45, .45, .43), (.28, .29, .31), (.38, .16, .15), (.52, .50, .44)]; z = 58; bay = 0
    while z > -70:
        if -50 < z < -33: z = -50.5; continue # accommodation block
        k = 10 if z < 48 else 8; k = 6 if z > 55 else k; tiers = [3, 4, 5, 5][min(bay, 3)] - (1 if z < -60 else 0) + (r.random() < .25) - (r.random() < .25)
        L = 12.2; cols = [max(2, tiers - (r.random() < .22)) for _ in range(k)]; w = 2.44
        if lod == 0:
            for c in range(k):
                x = (c - (k - 1) / 2) * 2.5; t = cols[c]
                for j in range(t):
                    cc = r.choice(CC); g = r.uniform(.8, 1.1); m.box((x, d + 1.3 + j * 2.6, z - L / 2), (w / 2, 1.28, L / 2 - .06), 'SIDING', tuple(q * g for q in cc), 4, 0, 'd' + ('' if j == t - 1 else 'u') + ('' if c == 0 or j >= cols[c - 1] else 'l') + ('' if c == k - 1 or j >= cols[c + 1] else 'r'))
        else:
            X = k * 1.25; T = max(cols); st = 1 if lod == 1 else 2
            for j in range(0, T, st):
                y0, y1 = d + j * 2.6, d + min(T, j + st) * 2.6
                for sg in (1, -1): p = [(sg * X, y0, z), (sg * X, y0, z - L), (sg * X, y1, z - L), (sg * X, y1, z)]; m.poly(p if sg > 0 else p[::-1], 'SIDING' if lod == 1 else 'METAL', r.choice(CC), 4 if lod == 1 else 0)
                if lod == 1: [m.poly([(-X + 2 * X * i / 3, y0, z), (-X + 2 * X * (i + 1) / 3, y0, z), (-X + 2 * X * (i + 1) / 3, y1, z), (-X + 2 * X * i / 3, y1, z)], 'METAL', r.choice(CC)) for i in range(3)]; m.poly([(X, y0, z - L), (-X, y0, z - L), (-X, y1, z - L), (X, y1, z - L)], 'METAL', r.choice(CC))
                else: m.poly([(-X, y0, z), (X, y0, z), (X, y1, z), (-X, y1, z)], 'METAL', r.choice(CC)); m.poly([(X, y0, z - L), (-X, y0, z - L), (-X, y1, z - L), (X, y1, z - L)], 'METAL', r.choice(CC))
            i2 = 5 if lod == 1 else 3; [m.poly([(-X + 2 * X * i / i2, d + T * 2.6, z), (-X + 2 * X * (i + 1) / i2, d + T * 2.6, z), (-X + 2 * X * (i + 1) / i2, d + T * 2.6, z - L), (-X + 2 * X * i / i2, d + T * 2.6, z - L)], 'METAL', r.choice(CC)) for i in range(i2)]
        z -= 13.3 if bay % 2 else 12.5; bay += 1
    W = (.78, .79, .76); m.bx(-11, 11, d, d + 21, -46.5, -35.5, 'METAL', W, 0, 'd'); m.bx(-13.2, 13.2, d + 21, d + 24, -43, -35.2, 'METAL', W); f = {0: 14, 1: 8, 2: 4}[lod]; m.bx(-3, 3, d, d + 22.5, -50.2, -46.5, 'METAL', (.16, .30, .33), 0, 'df'); m.cyl((0, d + 24, -40), (0, d + 33, -40), .5, .3, f // 2 + 2, 'METAL', W); m.cyl((0, 11, 70), (0, 24, 70), .4, .25, f // 2 + 2, 'METAL', W)
    for g, z in ((0, -35.5), (PI, -46.5)):
        q = M(); q.poly([(-12.9, d + 21.9, .33 if g == 0 else -3.45), (12.9, d + 21.9, .33 if g == 0 else -3.45), (12.9, d + 23.2, .33 if g == 0 else -3.45), (-12.9, d + 23.2, .33 if g == 0 else -3.45)], 'GLASS')
        for j in range(6 if lod < 2 else 0):
            for i in range(8): x = -9.4 + i * 2.7; q.poly([(x - .6, d + 2.4 + j * 3.1, .04), (x + .6, d + 2.4 + j * 3.1, .04), (x + .6, d + 3.4 + j * 3.1, .04), (x - .6, d + 3.4 + j * 3.1, .04)], 'HOUSEWIN', (1, 1, 1), housewin(1.2, 1.0, i * 5 + j * 11), [(0, 0), (1.2, 0), (1.2, 1), (0, 1)])
        m.add(q, (0, 0, z), g)
    if lod < 2: [m.box((s * 11.4, d + 12, -41), (.7, 1.0, 3), 'METAL', (.62, .28, .09)) for s in (-1, 1)]
    [m.box((x, y, z), (.5, .4, .5), 'EMISSIVE', c, 110) for x, y, z, c in ((0, d + 33.3, -40, COOL), (0, 24.3, 70, COOL), (13.4, d + 22, -36, (.1, 1, .3)), (-13.4, d + 22, -36, (1, .1, .06)))]
    return m
def gantry(lod): # ship-to-shore crane: water on +z; rails 16 m apart; boom 36 m over the water
    m = B(lod, 287); C = (.14, .28, .36); W = (.76, .77, .74); b = lambda x0, x1, y0, y1, z0, z1, c=C, s='': m.bx(x0, x1, y0, y1, z0, z1, 'METAL', c, 0, s); n = 8 if lod == 0 else 4
    for x in (-8, 8):
        for z in (-8, 8): b(x - .7, x + .7, 1.6, 31, z - .8, z + .8); b(x - 3.2, x + 3.2, .7, 1.6, z - .5, z + .5)
        b(x - .6, x + .6, 10.5, 12.1, -7.2, 7.2); b(x - .5, x + .5, 29.6, 31.4, -11, 9.5); m.cyl((x, 12.2, -7.4), (x, 29.4, 7.2), .38, .38, n, 'METAL', C, caps=False); m.cyl((x * .9, 31.2, 7.6), (x * .35, 45, 5.5), .55, .42, n, 'METAL', C); m.cyl((x * .9, 31.2, -7.8), (x * .35, 44.6, 5.2), .36, .30, n, 'METAL', C)
        for y in (43.6,): m.cyl((x * .36, y, 5.5), (x * .30, 34.2, 38), .16, .16, n if lod < 2 else 3, 'METAL', C, caps=False); m.cyl((x * .36, y, 5.5), (x * .30, 34.2, 22), .16, .16, n if lod < 2 else 3, 'METAL', C, caps=False); m.cyl((x * .36, y, 5.2), (x * .30, 34.2, -20), .16, .16, n if lod < 2 else 3, 'METAL', C, caps=False)
    for z in (-8, 8): b(-7.3, 7.3, 29.7, 31.2, z - .6, z + .6)
    b(-3.0, 3.0, 44.4, 45.4, 5.0, 6.0); [b(s * 2.4 - .45, s * 2.4 + .45, 32.3, 34.2, -24, 44) for s in (-1, 1)]; [b(-1.95, 1.95, 32.9, 33.8, z - .3, z + .3) for z in ((-23.6, -12, 0, 12, 24, 34, 43.6) if lod < 2 else (43.6,))]; [b(s * 2.4 - .4, s * 2.4 + .4, 31.4, 32.3, z - .5, z + .5) for s in (-1, 1) for z in (-8, 8)]
    b(-3.6, 3.6, 34.2, 38.4, -21, -12, W); b(-2.6, 2.6, 31.4, 32.25, 14, 18, (.55, .42, .12)); b(1.0, 2.9, 28.9, 31.3, 18.2, 20.6, W); [m.cyl((x, 31.4, z), (x * .9, 17.5, z), .06, .06, 3, 'METAL', DARK, caps=False) for x in (-1.8, 1.8) for z in (14.6, 17.4)] if lod < 2 else None; b(-3.0, 3.0, 17.0, 17.5, 14.8, 17.2, (.55, .42, .12)) if lod < 2 else None
    if lod < 2:
        m.poly([(1.1, 29.1, 20.62), (2.8, 29.1, 20.62), (2.8, 31.0, 20.62), (1.1, 31.0, 20.62)], 'GLASS')
        for x in (-8, 8):
            for z in (-8, 8): [m.cyl((x + e - .0, .42, z - .22), (x + e, .42, z + .22), .42, .42, 10 if lod == 0 else 5, 'METAL', (.12, .12, .12)) for e in (-2.7, -1.6, 1.6, 2.7)]; b(x - 3.2, x + 3.2, 1.6, 1.75, z - .52, z + .52, (.55, .42, .12))
        for s in (-1, 1): m.rail([(s * 3.3, -24), (s * 3.3, 44)], 1.1, 32.4, 'METAL', (.55, .42, .12), 0, .03, posts=4); b(s * 3.1 - .28, s * 3.1 + .28, 32.3, 32.38, -24, 44, (.4, .41, .4))
        q = B(lod); y, z = 1.7, 0 # zigzag stairs up the landward leg
        for i in range(10): za, zb = (-2.4, 2.4) if i % 2 == 0 else (2.4, -2.4); [m.two([(-9.6 + e, y, za - 8 + 2.4), (-9.6 + e, y + .3, za - 8 + 2.4), (-9.6 + e, y + 3.1, zb - 8 + 2.4), (-9.6 + e, y + 2.8, zb - 8 + 2.4)], 'METAL', (.55, .42, .12)) for e in ((0, .8) if lod == 0 else (0,))]; m.poly([(-9.6, y + .02, za - 5.6), (-8.8, y + .02, za - 5.6), (-8.8, y + 2.82, zb - 5.6), (-9.6, y + 2.82, zb - 5.6)][::1 if i % 2 else -1], 'METAL', (.36, .37, .36)); b(-9.7, -8.7, y + 2.75, y + 2.85, zb - 5.6 - .5, zb - 5.6 + .5, (.36, .37, .36)); y += 2.8
    if lod == 0:
        [b(x, x + .7, 34.7, 35.9, -11.98, -11.94, DARK) for x in (-2.6, -.4, 1.8)]; m.on('r', 3.62, lambda q: (q.text('海', 16.5, 36.4, 2.4, 0, 'METAL', C, w=.3))); m.on('l', -3.62, lambda q: q.text('海', -16.5, 36.4, 2.4, 0, 'METAL', C, w=.3)); [m.rail([(s * 3.5, -20.9), (s * 3.5, -12.1)], 1.0, 38.4, 'METAL', (.55, .42, .12), 0, .03) for s in (-1, 1)]; [m.cyl((x + a, 3, z + .86), (x + a, 28, z + .86), .04, .04, 4, 'METAL', DARK) for x in (8,) for z in (-8, 8) for a in (-.2, .2)]
    L = [(x, 29.4, z) for x in (-6, 6) for z in (8.9, -8.9)] + [(s * 3.2, 32.1, z) for s in (-1, 1) for z in (24, 38)]; [m.box(p, (.45, .15, .3), 'EMISSIVE', (1, .86, .62), 110) for p in L]; [m.box(p, (.22, .28, .22), 'EMISSIVE', (1, .06, .03), 100) for p in ((0, 45.7, 5.5), (0, 34.5, 43.8))]; return m
FAR = (50, 240, 4000)
model('cofish1', fish1, 'coast', 3.7, 3.4, 4.7, far=FAR, tags='village,old', lights=[(-.2, 2.4, .5, 14, 8, 3.5, 9, .2)])
model('cofish2', fish2, 'coast', 3.2, 4.2, 7.6, far=FAR, tags='village,old', lights=[(1.5, 2.4, .6, 14, 8, 3.5, 9, .2)])
model('cofish3', fish3, 'coast', 2.75, 4.7, 7.2, far=FAR, tags='village,old', lights=[(.35, 2.2, .8, 14, 8, 3.5, 9, .2)])
model('cofish4', fish4, 'coast', 4.4, 3.8, 4.7, far=FAR, tags='village,old', lights=[(.6, 2.4, -1.2, 14, 8, 3.5, 9, .2)])
model('cofish5', fish5, 'coast', 3.7, 3.8, 7, far=FAR, tags='village', lights=[(2.2, 2.1, .5, 14, 8, 3.5, 9, .2)])
model('cofish6', fish6, 'coast', 2.15, 4.5, 7.5, far=FAR, tags='village', lights=[(0, 2.6, .5, 13, 9, 5, 9, .2)])
model('cofish7', fish7, 'coast', 5.4, 4.1, 7.6, far=FAR, tags='village,old', lights=[(-3, 2.1, 1.0, 14, 8, 3.5, 9, .2), (.4, 2.1, 1.0, 14, 8, 3.5, 9, .2)])
model('cooki1', oki1, 'coast', 6.2, 5.8, 5.4, far=FAR, tags='tropical,old', lights=[(-2.5, 2.2, -3.2, 14, 8, 3.5, 10, .2), (2.5, 2.2, -3.2, 14, 8, 3.5, 10, .2)])
model('cooki2', oki2, 'coast', 6.4, 3.8, 5.4, far=FAR, tags='tropical,old', lights=[(-3.1, 2.1, .7, 14, 8, 3.5, 10, .2)])
model('cooki3', oki3, 'coast', 5.6, 4.5, 8.2, far=FAR, tags='tropical,villa', lights=[(.4, 2.8, -.7, 14, 9, 4.5, 9, .2)])
model('cofunaya1', lambda l: funaya(l, 35, 1, BLACK, OLD, OLD), 'coast', 2.55, 5.25, 7, far=FAR, tags='village,water,old', lights=[(0, 2.1, -3, 14, 8, 3.5, 9, .2)])
model('cofunaya2', lambda l: funaya(l, 38, 2, BLUE, TAR, (.92, .90, .84), 11), 'coast', 5.0, 5.5, 7.8, far=FAR, tags='village,water,old', lights=[(-2.5, 2.1, -3, 14, 8, 3.5, 9, .2), (2.5, 2.1, -3, 14, 8, 3.5, 9, .2)])
model('costilt', stilt, 'coast', 4.6, 4.3, 6.9, far=FAR, tags='tropical,water,beach', lights=[(0, 3.6, -1.2, 14, 8, 3.5, 10, .2)])
model('covilla1', villa1, 'coast', 5.2, 4.5, 7.3, far=FAR, tags='villa,tropical', lights=[(1.4, 2.4, -2.0, 14, 8.5, 4, 10, .2), (-3, 2.6, -1.2, 12, 8, 4, 9, .2)])
model('covilla2', villa2, 'coast', 6.0, 4.7, 8.4, far=FAR, tags='villa', lights=[(-1, 2.5, -.8, 14, 8.5, 4, 10, .2), (1, 2.5, -.8, 14, 8.5, 4, 10, .2)])
model('covilla3', villa3, 'coast', 5.6, 4.2, 9.5, far=FAR, tags='villa', lights=[(-.2, 2.9, .3, 14, 8.5, 4, 10, .2)])
model('cobeachhouse', modern, 'coast', 7.2, 6.5, 6.5, far=FAR, tags='villa,beach,modern', boxes=[(-2.2, -9.6, 4.4, 3.4, -2.5, 6.4), (3.9, -9.8, 2.5, 3.2, -2.5, 6.4), (0, -2.6, 7.2, 2.6, -2.5, .35)], lights=[(3.4, 2.9, -6.0, 14, 9, 5, 10, .25), (-2.2, 2.6, -7.6, 16, 12, 8, 12, .8)])
model('cosurfshop', surfshop, 'coast', 4.0, 4.3, 5.2, far=FAR, tags='beach,shop', lights=[(1.1, 2.5, .8, 14, 9, 5, 10, .2), (-1.8, 2.2, .7, 9, 9.5, 10, 9, .6)])
model('cobar', bar, 'coast', 4.1, 4.15, 6, far=FAR, tags='beach,tropical,shop', boxes=[(0, -4.15, 4.1, 4.15, -1.5, .25), (0, -4.1, 2.6, 2.0, 0, 2.9)], lights=[(-1.3, 2.3, -2.0, 15, 8, 3.2, 10, .2), (1.3, 2.3, -2.0, 15, 8, 3.2, 10, .2)])
model('cokiosk', kiosk, 'coast', 1.9, 1.6, 3.7, far=FAR, tags='beach,shop,small', lights=[(-.2, 2.2, .7, 11, 12, 13, 8, .4)])
model('coguard', guard, 'coast', 3.5, 3.8, 9.2, far=FAR, tags='beach', boxes=[(0, -4.3, 2.6, 2.7, -2.5, 5.9), (0, -3.9, 3.5, 3.7, 2.8, 4)], lights=[(0, 5.5, -1.2, 10, 11, 12, 14, .5)])
model('coseafood', seafood, 'coast', 6.0, 7.75, 5.4, far=FAR, tags='harbour,beach,shop,overwater', lights=[(-1.45, 2.4, 1.0, 16, 7, 3, 11, .25), (1.9, 2.4, 1.0, 16, 7, 3, 11, .25), (0, 2.8, -12.5, 16, 10, 5, 13, .4)])
model('cohotel', hotel, 'coast', 10.5, 6.0, 19.6, far=(70, 320, 5000), tags='beach,big', lights=[(-.2, 3.1, 0, 18, 13, 8, 14, .6), (-6.5, 2.6, -.8, 14, 12, 9, 12, .8), (-5, 18, 0, 20, 9, 5, 16, .8)])
model('coguest', guest, 'coast', 6.8, 4.4, 8.6, far=FAR, tags='village,old,big', lights=[(.75, 2.2, 1.4, 16, 10, 5, 11, .25), (2.85, 2.2, 1.4, 16, 10, 5, 11, .25)])
model('comarket', market, 'coast', 13, 6.5, 8.6, far=(60, 300, 4500), tags='harbour,big', boxes=[(0, -6.5, 13, 6.5, -2.5, .22), (0, -12.9, 13, .15, 0, 5.2), (12.9, -9.2, .15, 3.7, 0, 5.2), (-12.9, -9.2, .15, 3.7, 0, 5.2)], lights=[(-9.5, 4.6, -3, 18, 20, 21, 14, .8), (0, 4.6, -3, 18, 20, 21, 14, .8), (9.5, 4.6, -3, 18, 20, 21, 14, .8)])
model('conetshed', netshed, 'coast', 5.4, 2.5, 4.8, far=FAR, tags='harbour,village,small', lights=[(0, 3.0, -1.5, 13, 9, 5, 10, .2)])
model('coworkshop', workshop, 'coast', 4.8, 6.0, 6.7, far=FAR, tags='harbour', boxes=[(0, -8.5, 4.8, 3.5, -2.5, 6), (0, -3.3, 1.1, 3.3, 0, 2)], lights=[(0, 4.5, -4.4, 15, 12, 8, 13, .4)])
model('cooffice', office, 'coast', 5.2, 4.2, 9.5, far=FAR, tags='harbour', lights=[(1.2, 2.7, .7, 13, 14, 15, 11, .4)])
model('coschool', school, 'coast', 13, 4.2, 9.7, far=(60, 300, 4500), tags='village,big', lights=[(0, 2.9, .7, 13, 12, 9, 11, .4)])
model('cobath', bath, 'coast', 6, 5.5, 15.5, far=FAR, tags='village,old', lights=[(-2.1, 2.1, .7, 16, 10, 5, 11, .25), (2.1, 2.1, .7, 16, 10, 5, 11, .25)])
model('copost', post, 'coast', 3.3, 2.1, 4.3, far=FAR, tags='village,beach,small', lights=[(.74, 2.0, .5, 14, 9, 5, 9, .15)])
SEAFAR = (120, 700, 5000)
model('colighthouse28', lambda l: lighthouse(l, 24.2, 3.4, 1.9, [(.86, .86, .83)], True), 'landmark', 4.6, 9.0, 28.5, far=(140, 700, 5000), centre=True, tags='harbour', boxes=[(0, 0, 3.2, 3.2, -3, 28), (0, -5.9, 3.2, 3.1, -3, 4)], lights=[(0, 26.4, 0, 90, 78, 52, 70, .8), (0, 3.0, 3.9, 14, 8, 3.5, 9, .2)])
model('colighthouse18', lambda l: lighthouse(l, 14.8, 2.4, 1.45, [(.62, .10, .06), (.86, .86, .83)] * 2 + [(.62, .10, .06)], False), 'landmark', 3.5, 3.5, 18.2, far=(120, 700, 5000), centre=True, tags='harbour', boxes=[(0, 0, 2.5, 2.5, -3, 18)], lights=[(0, 16.6, 0, 80, 68, 44, 60, .8), (0, 3.0, 2.9, 14, 8, 3.5, 9, .2)])
model('copier', pier, 'prop', 6, 3, .5, lods=2, far=(110, 1500), centre=True, tags='harbour,piece,deck', boxes=[(0, 0, 6, 3, -1.15, 0), (0, 2.88, 6, .12, 0, .3), (0, -2.88, 6, .12, 0, .3)])
model('cojetty', jetty, 'prop', 3, 1.4, .75, lods=2, far=(70, 900), centre=True, tags='harbour,beach,piece,deck', boxes=[(0, 0, 3, 1.2, -.3, 0)])
model('cotetrapods', tetrapods, 'prop', 4.6, 3.0, 2.4, lods=2, far=(80, 1500), centre=True, tags='harbour,water,breakwater', boxes=[(0, 0, 4, 2.4, -2.5, 1.4)])
model('coquay', quay, 'prop', 6, .75, .5, lods=2, far=(80, 1500), centre=True, tags='harbour,piece,wall', boxes=[(0, 0, 6, .6, -7, 0), (0, .44, 6, .12, 0, .3)])
model('cofishboat', fishboat, 'prop', 1.2, 4.6, 4.9, lods=2, far=(60, 1200), centre=True, tags='harbour,water,boat', boxes=[(0, 0, 1.1, 3.9, -.4, 1.0), (0, -.9, .75, 1.1, 0, 2.2)])
model('cotrawler', trawler, 'landmark', 2.6, 10.0, 9.4, far=(80, 420, 4000), centre=True, tags='harbour,water,boat', boxes=[(0, 0, 2.5, 8.8, -1.6, 2.0), (0, -.7, 1.8, 2.8, 0, 5.2)], lights=[(0, 5.0, 1.9, 13, 14, 15, 13, .3), (0, 4.6, -6.5, 13, 14, 15, 13, .3)])
model('cosquidboat', squid, 'landmark', 1.95, 8.6, 6.4, far=(80, 420, 5000), centre=True, tags='harbour,water,boat', boxes=[(0, 0, 1.9, 7.4, -.9, 1.3), (0, -2.6, 1.1, 2.0, 0, 3)], lights=[(0, 3.6, z, 26, 30, 32, 20, 1.0) for z in (3, -3.5)])
model('coyacht', yacht, 'landmark', 1.7, 6.7, 14.2, far=(70, 380, 3000), centre=True, tags='harbour,water,boat', boxes=[(0, 0, 1.5, 5.2, -.5, 1.4)])
model('corowboat', rowboat, 'prop', .75, 2.4, .7, lods=2, far=(40, 500), centre=True, tags='harbour,beach,water,boat', boxes=[(0, 0, .7, 2.1, -.2, .5)])
model('coboardrack', boardrack, 'prop', 3.2, 2.0, 2.5, lods=2, far=(50, 500), centre=True, tags='beach', boxes=[(-1.5, -.1, 1.6, .5, 0, 2.2), (1.7, 0, .7, 1.6, 0, 1.2)])
model('cobuoy', buoy, 'prop', 1.2, 1.2, 4.3, lods=2, far=(60, 1500), centre=True, tags='water', boxes=[(0, 0, 1.1, 1.1, -.7, 3)], lights=[(0, 3.5, 0, 9, 1.2, .6, 12, .2)])
model('cobeachset', loungers, 'prop', 1.9, 1.5, 2.4, lods=2, far=(50, 450), centre=True, tags='beach', boxes=[(0, .1, 1.2, 1.1, 0, .6)], breaks=6)
model('covolley', volley, 'prop', 6.1, 8, 2.6, lods=2, far=(80, 500), centre=True, tags='beach', boxes=[(-4.7, 0, .1, .1, 0, 2.5), (4.7, 0, .1, .1, 0, 2.5)])
model('cofishrack', fishrack, 'prop', 2.5, .8, 2, lods=2, far=(45, 450), centre=True, tags='harbour,village', boxes=[(0, 0, 2.4, .6, 0, 1.9)], breaks=7)
model('copots', pots, 'prop', 2.1, .6, 1.4, lods=2, far=(40, 400), centre=True, tags='harbour', boxes=[(-.1, 0, 1.5, .4, 0, 1.2)], breaks=5)
model('conets', heap, 'prop', 2.8, 1.6, 1.0, lods=2, far=(45, 450), centre=True, tags='harbour', boxes=[(.1, .1, 1.8, 1.1, 0, .7)])
model('coboatcrane', boatcrane, 'prop', .9, 6.0, 6.6, lods=2, far=(80, 1200), centre=True, tags='harbour', boxes=[(0, 0, .8, .8, -.5, .4), (0, 0, .3, .3, 0, 5)])
model('coseastairs', seastairs, 'prop', 3, 3.0, .95, lods=2, far=(70, 800), centre=True, tags='beach,piece', boxes=[(-2.15, -1.3, .85, .3, -4, .95), (2.15, -1.3, .85, .3, -4, .95), (0, .4, 1.6, 2.0, -4, -1.6)])
model('coshower', shower, 'prop', 1.1, 1.1, 2.4, lods=2, far=(40, 350), centre=True, tags='beach', boxes=[(0, 0, .2, .2, 0, 2.4)])
model('covendhut', vendhut, 'prop', 2.3, 1.15, 2.75, lods=2, far=(60, 700), centre=True, tags='beach,village,harbour', boxes=[(0, -.2, 2.1, .65, -.5, 2.7)], lights=[(-.75, 1.5, .8, 10, 11, 12, 8, .5)])
model('cosharktower', sharktower, 'prop', 1.6, 2.4, 9.1, lods=2, far=(80, 1200), centre=True, tags='beach', boxes=[(x, z, .15, .15, 0, 4.2) for x in (-1.3, 1.3) for z in (-1.3, 1.3)])
model('coflags', flags, 'prop', 9.5, .6, 6.4, lods=2, far=(110, 900), centre=True, tags='beach,harbour', boxes=[(-8 + i * 4, 0, .1, .1, 0, 5) for i in range(5)], breaks=9)
model('coferry', ferry, 'landmark', 6.2, 25.1, 16.2, far=(160, 800, 6000), centre=True, tags='harbour,water,boat,big', boxes=[(0, -1, 5.5, 21.5, -2.2, 5.6), (0, -3, 5.1, 13.8, 5, 8.4), (0, 7.3, 4.6, 2.9, 8, 11)], lights=[(5.8, 4.8, 0, 14, 10, 6, 16, .4), (-5.8, 4.8, 0, 14, 10, 6, 16, .4), (0, 5.0, -21.6, 14, 14, 14, 16, .6)])
model('cocontainership', container, 'landmark', 13.4, 87, 41.5, far=(420, 1600, 12000), centre=True, tags='water,far,big', boxes=[(0, 0, 13, 78, -7, 20), (0, -41, 13, 6, 0, 32)], lights=[(0, 27, -31, 30, 32, 34, 40, 1)])
model('cogantry', gantry, 'landmark', 11.2, 44, 46, far=(260, 1100, 8000), centre=True, tags='harbour,big', boxes=[(x, z, 3.2, .8, 0, 1.75) for x in (-8, 8) for z in (-8, 8)] + [(x, 0, .7, 8.8, 10, 31) for x in (-8, 8)], lights=[(0, 29, 9, 60, 50, 34, 45, 1), (0, 29, -9, 60, 50, 34, 45, 1), (0, 32, 26, 60, 50, 34, 45, 1)])
done()
