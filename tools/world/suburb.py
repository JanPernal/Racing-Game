# The suburbs (kind 'suburb'), the quarter of modern houses (kind 'modern') and what stands in their streets and gardens (kind 'prop'). All names start with sb, modern houses with sbm.
# Walls are described from outside: F(m, side, pos) is a wall plane with a to the right, y up and d towards the viewer. Every level is made by the same code; fit() then drops the least visible parts until the level is within its limit.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
pi = math.pi
WHITE, DARK, ALU, BRONZE, STEEL, CREAM = (1, 1, 1), (.07, .07, .075), (.62, .62, .60), (.16, .12, .09), (.60, .61, .60), (.80, .77, .70)
CON, GREYTILE, BLUETILE, REDTILE, BROWNTILE = (.50, .50, .48), (.17, .18, .20), (.09, .14, .24), (.33, .14, .09), (.20, .13, .10)
TIMBER, OLDWOOD, CEDAR = (.30, .19, .12), (.24, .19, .15), (.50, .33, .20)
WARM, COOL = (1, .72, .42), (.88, .95, 1)
LIMITS = {'house': (7000, 1200, 60), 'mid': (9000, 1500, 80), 'landmark': (30000, 5000, 600), 'prop': (2500, 300, 60)}

class H(M):
    """Polygon soup that knows its detail level and which faces belong to one part."""
    def __init__(s, lod): super().__init__(); s.lod = lod; s.tag = []; s.n = 0; s.w = 1.0; s.lights = []
    def mark(s, k):
        s.n += 1; s.tag += [(s.n, s.w)] * (len(s.f) - k)
    def poly(s, *a, **k): i = len(s.f); super().poly(*a, **k); s.mark(i)
    def mesh(s, *a, **k): i = len(s.f); super().mesh(*a, **k); s.mark(i)
    def cyl(s, a, b, ra, rb, n, mat, col=WHITE, par=0, caps=True, smooth=True):
        if s.lod and max(ra, rb) < (.03 if s.lod == 1 else .3): return
        super().cyl(a, b, ra, rb, n if not s.lod else min(n, 8 if ra > .5 else 5), mat, col, par, caps and (not s.lod or ra > .15), smooth)
    def add(s, o, off=(0, 0, 0), rot=0, sc=1):
        super().add(o, off, rot, sc); s.tag += [(s.n + t, w * s.w) for t, w in o.tag]; s.n += o.n + 1
    def bx(s, x0, x1, y0, y1, z0, z1, mat, col=WHITE, par=0, skip=''): s.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0) / 2, abs(y1 - y0) / 2, abs(z1 - z0) / 2), mat, col, par, 0, skip)
def fit(m, limit):
    tri = lambda f: len(f[0]) - 2; total = sum(map(tri, m.f))
    if total <= limit: return m
    parts = {}
    for i, f in enumerate(m.f):
        p = [m.v[k] for k in f[0]]; n = sum(((p[k] - p[0]).cross(p[k + 1] - p[0]) for k in range(1, len(p) - 1)), V(0, 0, 0)) / 2; area = n.length; c = sum(p, V(0, 0, 0)) / len(p); t, w = m.tag[i]
        if m.lod == 2: t = i; w *= .02 if n.y < -.6 * area or c.y < -.6 and area < 4 else .8 if n.z < -.6 * area else 1
        q = parts.setdefault(t, [0, 0, []]); q[0] += area * w; q[1] += tri(f); q[2].append(i)
    drop = set()
    for t, (area, n, faces) in sorted(parts.items(), key=lambda e: (e[1][0] / e[1][1], e[0])):
        if total <= limit: break
        total -= n; drop.update(faces)
    m.f = [f for i, f in enumerate(m.f) if i not in drop]; m.tag = [t for i, t in enumerate(m.tag) if i not in drop]; used = sorted({k for f in m.f for k in f[0]}); at = {k: i for i, k in enumerate(used)}; m.v = [m.v[k] for k in used]; m.f = [([at[k] for k in f[0]],) + f[1:] for f in m.f]; return m
def dice(*k): return random.Random(int(sum(abs(v) * q for v, q in zip(k, (917, 3571, 127, 7919))) + 5))

# ------------------------------------------------------------ writing: strokes on a grid of 4 x 6 (letters) or 15 x 15 (Japanese)
GLYPH = {k: [[(int(p[0], 16), int(p[1], 16)) for p in l.split()] for l in v.split('|')] for k, v in {
    'A': '00 26 40|12 32', 'B': '00 06 36 45 44 33 03|33 42 41 30 00', 'C': '45 36 16 05 01 10 30 41', 'D': '00 06 26 44 42 20 00', 'E': '46 06 00 40|03 33', 'F': '46 06 00|03 33', 'G': '45 36 16 05 01 10 30 41 43 23', 'H': '00 06|40 46|03 43', 'I': '20 26', 'K': '00 06|46 03 40', 'L': '06 00 40', 'M': '00 06 23 46 40', 'N': '00 06 40 46', 'O': '10 01 05 16 36 45 41 30 10', 'P': '00 06 36 45 44 33 03',
    'R': '00 06 36 45 44 33 03|23 40', 'S': '45 36 16 05 04 13 33 42 41 30 10 01', 'T': '06 46|26 20', 'U': '06 01 10 30 41 46', 'V': '06 20 46', 'W': '06 10 23 30 46', 'X': '00 46|06 40', 'Y': '06 23 46|23 20', 'Z': '06 46 00 40', '0': '10 01 05 16 36 45 41 30 10', '1': '15 26 20', '2': '05 16 36 45 44 00 40', '3': '06 46 23 33 42 41 30 10 01', '4': '30 36 02 42', '5': '46 06 03 33 42 41 30 10 01', '6': '36 16 05 01 10 30 41 42 33 03', '7': '06 46 10', '8': '13 04 05 16 36 45 44 33 13 02 01 10 30 41 42 33', '9': '10 30 41 45 36 16 05 04 13 43', '-': '13 33', '.': '20 21', ' ': '00 00',
    'ゆ': '2d 27 24 37 4a 6c 9d cc e9 e6 d4 a3 83|8f 87 73 50', '交': '8f 8c|1c fc|5a 27|ab e7|b8 74 10|57 94 f0', '番': 'df 3d|1b fb|8e 88|7b 18|9b f8|37 30 d0 d7 37|34 d4|87 80', '集': '5f 1b|4c 45|4d ed|4a da|48 d8|45 e5|9f 95|03 f3|85 80|72 10|92 f0', '会': '8f 09|8f f9|5a ba|27 e7|77 41 c2|a4 e0', '所': '1e 7e|2b 7b 77 27|2b 24 00|ee 9c 94 70|99 f9|c9 c0', 'た': '1c 9c|6f 20|98 e8|96 92 b1 f1', 'ば': '2e 21|6a fa|bd b3 91 62 74 a4 f0|df dc|ff fc', 'こ': '3c cc b9|35 33 52 d2', '湯': '1e 3c|0a 28|00 36|6f 69 d9 df 6f|6c dc|47 f7|65 e5 c0 a1|95 40|b5 70', '米': '8f 80|18 f8|3d 6a|dd aa|78 11|98 f1', 'P': '00 06 36 45 44 33 03'}.items()}
def write(F, s, a, y, h, d, col, mat='METAL', par=0, tall=False, bold=.16): # middle a, lower edge y, height of a letter h; tall: one below the other
    m = F.m
    if m.lod == 2: return
    big = ord(s[0]) > 999; g = 15 if big else 6; wd = h if big else h * 4 / 6; step = wd * (1.14 if big else 1.42); x = a - wd / 2 if tall else a - (len(s) * step - (step - wd)) / 2; wt = h * (.05 if big else bold / 2)
    for c in s:
        for l in GLYPH[c]:
            for (px, py), (qx, qy) in zip(l, l[1:]):
                p, q = V(x + px * h / g, y + py * h / g, 0), V(x + qx * h / g, y + qy * h / g, 0); e = q - p
                if e.length < .001: continue
                e.normalize(); n = V(-e.y, e.x, 0) * wt; e *= wt * .8; m.poly([F.P(v.x, v.y, d) for v in (p - e - n, q + e - n, q + e + n, p - e + n)], mat, col, par)
        if tall: y -= h * 1.15
        else: x += step

# ------------------------------------------------------------ things on a wall
class F:
    """Wall plane: f faces +z, b -z, r +x, l -x; pos is where it lies. t(depth) turns metres behind the front corner z1 into a on a side wall."""
    def __init__(s, m, side, pos, z1=0): s.m, s.side, s.pos, s.z1 = m, side, pos, z1
    def P(s, a, y, d): return (a, y, s.pos + d) if s.side == 'f' else (-a, y, s.pos - d) if s.side == 'b' else (s.pos + d, y, -a) if s.side == 'r' else (s.pos - d, y, a)
    def t(s, t): return t - s.z1 if s.side == 'r' else s.z1 - t if s.side == 'l' else -t if s.side == 'b' else t
    def quad(s, a0, a1, y0, y1, d, mat, col=WHITE, par=0, uv=None):
        if uv == 1: uv = [(0, 0), (a1 - a0, 0), (a1 - a0, y1 - y0), (0, y1 - y0)]
        elif uv == 2: uv = [(a0, y0), (a1, y0), (a1, y1), (a0, y1)]
        s.m.poly([s.P(a0, y0, d), s.P(a1, y0, d), s.P(a1, y1, d), s.P(a0, y1, d)], mat, col, par, uv)
    def box(s, a0, a1, y0, y1, d0, d1, mat, col=WHITE, par=0, skip='b'):
        q = [s.P(a, y, d) for a in (a0, a1) for y in (y0, y1) for d in (d0, d1)]; k = {'l': (0, 1, 3, 2), 'r': (5, 4, 6, 7), 'd': (0, 4, 5, 1), 'u': (3, 7, 6, 2), 'b': (4, 0, 2, 6), 'f': (1, 5, 7, 3)}
        s.m.mesh(q, [k[c] for c in k if c not in skip], mat, col, par, False)
    def cyl(s, p, q, r0, r1, n, mat, col=WHITE, par=0, caps=True): s.m.cyl(s.P(*p), s.P(*q), r0, r1, n, mat, col, par, caps)
    def tube(s, pts, r, n, mat, col=WHITE, par=0):
        for p, q in zip(pts, pts[1:]): s.cyl(p, q, r, r, n, mat, col, par, False)
    def wall(s, a0, a1, y0, y1, mat, col=WHITE, par=0, wins=(), fr=DARK, rec=.10):
        """A wall with real openings. wins: (middle, sill height, width, height, style)."""
        m = s.m
        if m.lod: s.quad(a0, a1, y0, y1, 0, mat, col, par, 2)
        else:
            cuts = sorted({a0, a1} | {max(a0, min(a1, w[0] + e * w[2] / 2)) for w in wins for e in (-1, 1)}); strips = []
            for p, q in zip(cuts, cuts[1:]):
                if q - p < .001: continue
                mid = (p + q) / 2; hole = sorted((w[1], w[1] + w[3]) for w in wins if abs(mid - w[0]) < w[2] / 2); solid = []; y = y0
                for h0, h1 in hole:
                    if h0 > y + .001: solid.append((y, h0))
                    y = max(y, h1)
                if y < y1 - .001: solid.append((y, y1))
                if strips and strips[-1][2] == solid: strips[-1][1] = q
                else: strips.append([p, q, solid])
            for p, q, solid in strips:
                for h0, h1 in solid: s.quad(p, q, h0, h1, 0, mat, col, par, 2)
        for w in wins: s.win(*w, fr=fr, rec=rec, back=(mat, col, par))
    def win(s, a, y, w, h, sty='', fr=DARK, rec=.10, back=None):
        """What fills an opening. s shutter box, r railing, h hood, b bamboo blind, g grille, n plain; D front door, T sliding door with lattice, G garage shutter, S lit shop, O open dark bay, P pane without cross bar, E glowing room."""
        m = s.m; lod = m.lod; w, h = round(w, 1), round(h, 1); a0, a1, y1 = a - w / 2, a + w / 2, y + h; z = -rec if not lod else .04; seed = int(abs(a * 13.7 + y * 7.3 + s.pos * 5.1 + ord(s.side))) & 63; m.w = 3.0
        if 'D' in sty: s.quad(a0, a1, y, y1, z, 'WOOD', back and 'k' in sty and (.10, .09, .09) or 'w' in sty and (.62, .60, .55) or (.36, .22, .14)); m.w = 1
        elif 'G' in sty:
            s.quad(a0, a1, y, y1, z, 'SIDING', (.30, .31, .32) if 'k' in sty else (.66, .66, .64), 4 if 'v' in sty else 0); m.w = 1
            if not lod: s.box(a0, a1, y1 - .28, y1, -rec, .02, 'METAL', tuple(c * .9 for c in ((.30, .31, .32) if 'k' in sty else (.66, .66, .64)))); s.box(a - .2, a + .2, y + .35, y + .38, z, z + .03, 'METAL', (.2, .2, .2)); s.box(a0, a1, y, y + .07, z, z + .03, 'METAL', (.3, .3, .3))
        elif 'O' in sty: s.quad(a0, a1, y, y1, z, 'METAL', (.03, .03, .03)); m.w = 1
        elif 'S' in sty: s.quad(a0, a1, y, y1, z, 'HOUSEWIN', WHITE, 63 | 1 << 20, 1)
        elif 'E' in sty: s.quad(a0, a1, y, y1, z, 'EMISSIVE', (1, .70, .40), 14)
        else:
            n = max(1, math.ceil(w / 3.2)) if 'P' not in sty else max(1, math.ceil(w / 6.2))
            for k in range(n): q0 = a0 + w * k / n; ww = round(w / n, 1); s.quad(q0, q0 + w / n, y, y1, z, 'HOUSEWIN', WHITE, housewin(ww, h, seed if 'e' in sty else seed + k), [(0, 0), (ww, 0), (ww, h), (0, h)])
        m.w = 1
        if lod == 2: return
        shut = 's' in sty and h < 2.6
        if lod == 1:
            if shut: s.box(a0 - .1, a1 + .1, y1, y1 + .26, 0, .17, 'METAL', (.70, .69, .66))
            elif 'n' not in sty: s.quad(a0 - .06, a1 + .06, y - .08, y, .05, 'METAL', fr); s.quad(a0 - .06, a1 + .06, y1, y1 + .06, .05, 'METAL', fr)
        else:
            t = .045; o = .025 if 'n' not in sty else -.01; sk = 'b'
            s.box(a0 - .001, a0 + t, y, y1, -rec, o, 'METAL', fr, 0, 'bud'); s.box(a1 - t, a1 + .001, y, y1, -rec, o, 'METAL', fr, 0, 'bud'); s.box(a0 + t, a1 - t, y1 - t, y1 + .001, -rec, o, 'METAL', fr, 0, 'blr'); s.box(a0 + t, a1 - t, y - .001, y + t, -rec, o, 'METAL', fr, 0, 'blr')
            if 'n' not in sty and 'D' not in sty and 'T' not in sty: s.box(a0 - .05, a1 + .05, y - .05, y - .002, 0, .075, 'METAL', fr)
            if shut: s.box(a0 - .12, a1 + .12, y1 + .01, y1 + .26, 0, .17, 'METAL', (.70, .69, .66)); [s.box(e - .03, e + .03, y, y1, .0, .08, 'METAL', (.62, .61, .58)) for e in (a0 - .055, a1 + .055)]
            if 'h' in sty: s.box(a0 - .15, a1 + .15, y1 + .10, y1 + .13, 0, .30, 'METAL', fr)
        if 'r' in sty: s.bars(a0 - .06, a1 + .06, y + .05, y + .62, .17, fr, .13); [s.box(e - .015, e + .015, y + .3, y + .34, 0, .17, 'METAL', fr) for e in (a0 - .04, a1 + .04)]
        if 'g' in sty: s.bars(a0, a1, y, y1, .06, (.55, .55, .53), .10)
        if 'b' in sty: b = dice(a, y); lo = y + h * b.uniform(.15, .45); s.box(a0 + .02, a1 - .1, lo, y1 - .02, .05, .07, 'WOOD', (.66, .55, .34)); [s.box(a0 + .02, a1 - .1, q, q + .02, .07, .078, 'WOOD', (.35, .28, .17), 0, 'blr') for q in (lo + .02, lo + (y1 - lo) * .35, lo + (y1 - lo) * .7)] if not lod else None
        if 'T' in sty and not lod:
            for k in range(1, int(w / .14)): q = a0 + w * k / int(w / .14); s.box(q - .012, q + .012, y + .05, y1 - .05, -rec + .015, -rec + .05, 'WOOD' if fr != ALU else 'METAL', fr, 0, 'bud')
            for q in (y + .62, y + 1.25): s.box(a0, a1, q, q + .04, -rec + .015, -rec + .055, 'WOOD' if fr != ALU else 'METAL', fr, 0, 'blr')
            s.box(a0, a1, y, y + .22, -rec + .015, -rec + .05, 'WOOD' if fr != ALU else 'METAL', fr, 0, 'blr')
        if 'D' in sty and not lod:
            s.box(a1 - .20, a1 - .16, y + .75, y + 1.30, -rec, -rec + .06, 'METAL', (.75, .75, .74)); s.quad(a0 + .16, a0 + .28, y + .35, y1 - .25, -rec + .016, 'HOUSEWIN', WHITE, housewin(.3, 1.4, seed), [(.05, 0), (.15, 0), (.15, 1.4), (.05, 1.4)]); s.box(a0 + .02, a1 - .02, y, y + .10, -rec, -rec + .02, 'METAL', (.45, .45, .44))
            for q in (.45, .9, 1.35): s.box(a0 + .36, a1 - .26, y + q, y + q + .012, -rec, -rec + .016, 'WOOD', (.14, .09, .06), 0, 'blr')
    def bars(s, a0, a1, y0, y1, d, col=DARK, pitch=.12, r=.009, mat='METAL', rail=True):
        m = s.m
        if m.lod == 2: return
        k = 3 if m.lod else 1; n = max(1, round((a1 - a0) / (pitch * k))); m.w = 2
        for i in range(n + 1):
            q = a0 + (a1 - a0) * i / n
            if m.lod: s.quad(q - r * 2, q + r * 2, y0, y1, d, mat, col)
            else: s.box(q - r, q + r, y0, y1, d - r, d + r, mat, col, 0, 'ud')
        if rail:
            for q in (y0, y1): s.box(a0 - r, a1 + r, q - .018, q + .018, d - .02, d + .02, mat, col, 0, '')
        m.w = 1
    def balcony(s, a0, a1, y, dep=1.1, sty='panel', col=(.9, .9, .88), par=1, wash=0, post=False, hi=1.05, side='lr', mat='SIDING'):
        m = s.m; s.box(a0, a1, y - .16, y, .0, dep, 'CONCRETE', (.55, .55, .53)); E = [('f', a0, a1)] + [(c, 0, 0) for c in side]
        for c, p, q in E:
            G = s if c == 'f' else None
            if sty == 'panel':
                if G: s.box(a0, a1, y - .10, y + hi, dep - .06, dep, mat, col, par, ''); s.box(a0 - .03, a1 + .03, y + hi, y + hi + .05, dep - .09, dep + .03, 'METAL', ALU, 0, '')
                else: e = a0 + .001 if c == 'l' else a1 - .061; s.box(e, e + .06, y - .10, y + hi, 0, dep - .06, mat, col, par, 'bf'); s.box(e - .02, e + .08, y + hi, y + hi + .05, 0, dep - .09, 'METAL', ALU, 0, 'bf')
            else:
                glass = sty == 'glass'; fc = col if not glass else (.42, .43, .43)
                if G:
                    if glass: s.box(a0 + .02, a1 - .02, y + .08, y + hi - .05, dep - .05, dep - .03, 'METAL', (.42, .50, .50), 0, ''); s.box(a0, a1, y + hi - .04, y + hi, dep - .07, dep, 'METAL', fc, 0, ''); [s.box(q - .02, q + .02, y, y + hi, dep - .07, dep - .02, 'METAL', fc, 0, '') for k in range(max(2, round((a1 - a0) / 1.2)) + 1) for q in [a0 + .02 + (a1 - a0 - .04) * k / max(2, round((a1 - a0) / 1.2))]]
                    else: s.bars(a0, a1, y + .08, y + hi, dep - .03, col); [s.box(q - .02, q + .02, y - .1, y + hi, dep - .05, dep - .01, 'METAL', col, 0, '') for q in (a0 + .02, (a0 + a1) / 2, a1 - .02)]
                else:
                    X = s.P(a0 if c == 'l' else a1, 0, 0); g = {'f': 'lr', 'r': 'fb', 'b': 'rl', 'l': 'bf'}[s.side]; E2 = F(m, g[0] if c == 'l' else g[1], X[0] if s.side in 'fb' else X[2]); w0, w1 = sorted((E2.at(s.P(a0, 0, 0)), E2.at(s.P(a0, 0, dep))))
                    if glass: E2.box(w0, w1 - .04, y + .08, y + hi - .05, -.04, -.02, 'METAL', (.42, .50, .50), 0, ''); E2.box(w0, w1, y + hi - .04, y + hi, -.07, 0, 'METAL', fc, 0, '')
                    else: E2.bars(w0, w1, y + .08, y + hi, -.02, col)
        if post: [s.box(q - .05, q + .05, -.3, y - .16, dep - .14, dep - .04, 'METAL', (.5, .5, .48), 0, '') for q in (a0 + .08, a1 - .08)]
        if wash: s.washing(a0 + .15, a1 - .15, y + 1.9, dep * .62, wash)
    def at(s, p): return p[0] if s.side == 'f' else -p[0] if s.side == 'b' else -p[2] if s.side == 'r' else p[2]
    def washing(s, a0, a1, y, d, fill=1.0, futon=True):
        m = s.m
        if m.lod == 2: return
        r = dice(a0, y, d); s.cyl((a0, y, d), (a1, y, d), .014, .014, 5, 'GALV')
        for q in (a0 + .15, a1 - .15): s.tube([(q, y, d), (q, y + .32, d - .1), (q, y + .32, 0)], .011, 4, 'GALV')
        a = a0 + .2
        while a < a0 + (a1 - a0) * fill - .4:
            w, h, c = r.choice([(.55, .62, 't'), (.34, .75, 'p'), (.62, .80, 'o'), (.30, .42, 'o'), (.5, .6, 't'), (.22, .26, 'o')]); col = r.choice([(.85, .85, .83), (.42, .55, .74), (.76, .48, .44), (.84, .78, .58), (.24, .27, .33), (.80, .82, .84), (.45, .56, .44)]); y0 = y - h - .02; f = .012
            if c == 't': s.box(a + .13, a + w - .13, y0, y - .02, d - f, d + f, 'SIDING', col, 6, ''); s.box(a, a + w, y - .24, y - .02, d - f * .8, d + f * .8, 'SIDING', col, 6, '')
            elif c == 'p': s.box(a, a + w, y - .28, y - .02, d - f, d + f, 'SIDING', col, 6, ''); [s.box(e, e + w * .44, y0, y - .28, d - f, d + f, 'SIDING', col, 6, '') for e in (a, a + w * .56)]
            else: s.box(a, a + w, y0, y - .02, d - f * .6, d + f * .6, 'SIDING', col, 6, '')
            a += w + r.uniform(.05, .22)
    def futon(s, a, y, d, w=1.0, col=(.80, .74, .68)): s.box(a - w / 2, a + w / 2, y - .62, y + .06, d, d + .07, 'SIDING', col, 6); s.box(a - w / 2, a + w / 2, y + .02, y + .07, d - .16, d + .05, 'SIDING', col, 6)
    def awning(s, a0, a1, y, dep=.95, drop=.35, col=(.10, .28, .20), stripe=None, mat='METAL'):
        m = s.m; n = max(1, round((a1 - a0) / .35)) if stripe and m.lod < 2 else 1
        for k in range(n):
            p, q = a0 + (a1 - a0) * k / n, a0 + (a1 - a0) * (k + 1) / n; c = stripe if stripe and k & 1 else col; m.poly([s.P(p, y - drop, dep), s.P(q, y - drop, dep), s.P(q, y, .02), s.P(p, y, .02)], mat, c); s.quad(p, q, y - drop - .2, y - drop, dep, mat, c)
        if m.lod < 2:
            for a in (a0, a1): m.poly([s.P(a, y - drop - .02, dep), s.P(a, y, .02), s.P(a, y - drop - .02, .02)], mat, col)
    def canopy(s, a0, a1, y, dep, th=.10, col=DARK, mat='METAL', soffit=None): s.box(a0, a1, y, y + th, 0, dep, mat, col); soffit and s.m.poly([s.P(a0 + .05, y - .02, .02), s.P(a1 - .05, y - .02, .02), s.P(a1 - .05, y - .02, dep - .05), s.P(a0 + .05, y - .02, dep - .05)][::-1], 'WOOD', soffit)
    def sign(s, kind, i, a, y, w, par=30, d=.10, box=(.12, .12, .13), th=.10, mat='SIGN'): # lower edge y
        h = w * {0: 4, 1: .25, 2: 1, 3: .5, 4: 1}[kind]; s.box(a - w / 2 - .05, a + w / 2 + .05, y - .05, y + h + .05, d - th, d, 'METAL', box, 0, ''); s.m.w = 4; s.m.poly([s.P(a - w / 2, y, d + .02), s.P(a + w / 2, y, d + .02), s.P(a + w / 2, y + h, d + .02), s.P(a - w / 2, y + h, d + .02)], mat, WHITE, par, sign_uv(kind, i)); s.m.w = 1
    def flag(s, i, a, y, w=.55, par=34): # sign standing out from the wall, seen from both sides
        h = w * 4; s.box(a - .07, a + .07, y - .05, y + h + .05, .18, .18 + w + .1, 'METAL', (.12, .12, .13), 0, ''); [s.box(a - .02, a + .02, y + q, y + q + .04, 0, .2, 'METAL', DARK) for q in (h * .2, h * .8)]; s.m.w = 4
        for e in (1, -1): p = [s.P(a + e * .09, y + v * h, .23 + (u if e < 0 else 1 - u) * w) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]; s.m.poly(p, 'SIGN', WHITE, par, sign_uv(0, i))
        s.m.w = 1
    def lamp(s, a, y, col=WARM, d=.07, real=(12, 7, 3.2), rad=9, par=60):
        s.box(a - .06, a + .06, y - .11, y + .11, .02, d + .06, 'EMISSIVE', col, par); s.box(a - .08, a + .08, y + .11, y + .13, 0, d + .1, 'METAL', DARK)
        if real: p = s.P(a, y, .5); s.m.lights.append((*p, *real, rad, .3))
    def led(s, a0, a1, y, d=.03, col=WARM, par=45, h=.03): s.box(a0, a1, y, y + h, d - .02, d, 'EMISSIVE', col, par, '')
    # ---- technique of the side walls
    def ac(s, a, y=0, wall=False):
        m = s.m
        if m.lod == 2: return
        c = (.80, .80, .76); s.box(a - .40, a + .40, y + .06, y + .64, .10, .40, 'METAL', c, 0, ''); s.quad(a - .33, a + .15, y + .10, y + .58, .416, 'METAL', (.10, .10, .10)) if m.lod else None
        if m.lod: return
        s.cyl((a - .09, y + .35, .39), (a - .09, y + .35, .418), .235, .235, 16, 'METAL', (.09, .09, .09)); s.cyl((a - .09, y + .35, .418), (a - .09, y + .35, .436), .06, .05, 8, 'METAL', c)
        for k in range(3): b = k * 2.094 + .4; m.poly([s.P(a - .09 + math.cos(b + e) * q, y + .35 + math.sin(b + e) * q, .424) for q, e in ((.05, -.4), (.20, -.25), (.21, .45), (.05, .4))], 'METAL', (.24, .24, .24))
        for q in range(-4, 5): e = math.sqrt(.235 ** 2 - (q * .05) ** 2); s.box(a - .09 - e, a - .09 + e, y + .347 + q * .05, y + .353 + q * .05, .43, .436, 'METAL', c, 0, 'blr')
        for q in (a - .28, a + .28): s.box(q - .05, q + .05, y - (.02 if not wall else .06), y + .06, .06 if not wall else 0, .42, 'CONCRETE' if not wall else 'GALV', (.45, .45, .44), 0, '')
        s.box(a + .24, a + .34, y + .2, y + .5, .40, .42, 'METAL', (.72, .72, .69))
    def hose(s, a, y0, y1): s.box(a - .04, a + .04, y0, y1, 0, .06, 'METAL', (.76, .75, .70)); s.box(a - .06, a + .06, y1, y1 + .12, 0, .09, 'METAL', (.76, .75, .70))
    def pipe(s, a, y1, y0=-.2, col=(.56, .53, .48)):
        s.cyl((a, y0, .07), (a, y1, .07), .038, .038, 7, 'METAL', col, 0, False)
        if not s.m.lod: [s.box(a - .055, a + .055, y, y + .03, 0, .115, 'METAL', STEEL) for y in range(1, int(y1), 2)]
    def vent(s, a, y): s.cyl((a, y, 0), (a, y, .07), .085, .085, 9, 'METAL', STEEL); s.cyl((a, y - .015, .07), (a, y - .02, .13), .10, .05, 9, 'METAL', STEEL)
    def meter(s, a, y=1.55, top=5): # electricity: grey box with a round glass and a conduit to the eaves
        s.box(a - .11, a + .11, y - .18, y + .18, 0, .09, 'METAL', (.62, .63, .60)); s.cyl((a, y + .03, .09), (a, y + .03, .15), .08, .07, 9, 'GLASS'); s.box(a - .012, a + .012, y + .18, top, .005, .03, 'METAL', (.30, .30, .30))
    def gas(s, a): # gas meter with its yellow-grey pipes
        s.box(a - .11, a + .11, .55, .83, .05, .22, 'METAL', (.68, .68, .64), 0, ''); s.box(a - .06, a + .06, .72, .78, .22, .235, 'METAL', (.1, .1, .1)); s.tube([(a - .07, .83, .13), (a - .07, .95, .13), (a - .28, .95, .10), (a - .28, -.2, .10)], .017, 6, 'GALV'); s.tube([(a + .07, .83, .13), (a + .07, 1.05, .13), (a + .07, 1.05, 0)], .017, 6, 'GALV')
    def heater(s, a, y=.9): s.box(a - .20, a + .20, y, y + .62, .03, .24, 'METAL', (.74, .73, .69)); s.box(a - .12, a + .12, y + .46, y + .54, .24, .27, 'METAL', (.25, .25, .25)); s.tube([(a - .1, y, .12), (a - .1, .1, .12)], .018, 5, 'METAL', (.8, .79, .75)); s.tube([(a + .06, y, .12), (a + .06, .1, .12)], .018, 5, 'METAL', (.8, .79, .75))
    def lpg(s, a): # two gas bottles on a chain
        for q in (a - .20, a + .20): s.cyl((q, 0, .24), (q, 1.05, .24), .16, .16, 11, 'METAL', (.50, .52, .52)); s.cyl((q, 1.05, .24), (q, 1.18, .24), .16, .06, 11, 'METAL', (.50, .52, .52)); s.cyl((q, 1.18, .24), (q, 1.32, .24), .07, .07, 7, 'METAL', (.42, .10, .08))
        s.box(a - .42, a + .42, .78, .80, .40, .41, 'GALV', WHITE, 0, ''); s.box(a - .15, a + .15, 1.38, 1.58, 0, .10, 'METAL', (.6, .6, .58)); s.box(a - .45, a + .45, -.1, .03, .03, .46, 'CONCRETE', CON)
    def dish(s, a, y):
        if s.m.lod: return
        m = s.m; s.tube([(a, y, 0), (a, y + .02, .25), (a, y + .2, .30)], .02, 5, 'GALV'); c = V(a + .03, y + .25, .36); n = 12; u = V(.92, 0, -.38); w = V(-.2, .85, -.48); ax = V(.35, .5, .8).normalized(); rim = [s.P(*(c + ax * .05 + u * math.cos(6.283 * k / n) * .23 + w * math.sin(6.283 * k / n) * .23)) for k in range(n)]; m.mesh([s.P(*(c - ax * .03))] + rim, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], 'METAL', (.82, .82, .80)); s.tube([tuple(c - w * .22), tuple(c + ax * .30)], .010, 4, 'GALV')
    def bracket(s, a, y, drop=None): # where the electric cable from the pole reaches the house
        if s.m.lod: return
        s.box(a - .03, a + .03, y - .05, y + .05, 0, .22, 'GALV'); s.cyl((a, y + .02, .17), (a, y + .14, .17), .035, .03, 7, 'METAL', (.85, .84, .80)); s.tube([(a, y + .1, .17), (a + .12, y - .22, .08), (a + .14, y - .7, .03)], .012, 4, 'RUBBER', WHITE, 1); s.box(a + .08, a + .20, y - .95, y - .7, 0, .06, 'METAL', (.45, .45, .44))
    def kit(s, what, top=5.6):
        """Short list of technique on a side wall: 'ac@3 pipe@.3 vent@2,2.6', depth behind the front corner and a height if needed."""
        for q in what.split():
            k, v = q.split('@'); v = [float(e) for e in v.split(',')]; a = s.t(v[0]); y = v[1:]
            if k == 'ac': s.ac(a); s.hose(a + .28, .5, y[0] if y else 2.5)
            elif k == 'acw': s.ac(a, y[0], True); s.hose(a + .30, y[0] + .4, y[0] + 1.2)
            elif k == 'pipe': s.pipe(a, top if not y else y[0])
            elif k == 'meter': s.meter(a, 1.55, top - .1)
            elif k == 'vent': s.vent(a, y[0] if y else 2.55)
            else: getattr(s, k)(a, *y)

# ------------------------------------------------------------ bodies and roofs
def base(m, x0, x1, z0, z1, y=.42, col=(.47, .47, .45)): # foundation; from far away the walls themselves reach down
    if m.lod < 2: m.bx(x0 - .02, x1 + .02, -2.5, y, z0 - .02, z1 + .02, 'CONCRETE', col, 0, 'd'); [(f.box(f.t(t) - .18, f.t(t) + .18, .12, .30, 0, .035, 'METAL', (.2, .2, .2))) for f, L in ((F(m, 'r', x1, z1), z1 - z0), (F(m, 'l', x0, z1), z1 - z0)) for t in (L * .22, L * .62)] if not m.lod else None
def body(m, x0, x1, z0, z1, y0, y1, mat='SIDING', col=WHITE, par=1, f=(), b=(), l=(), r=(), fr=DARK, rec=.10, sides='fblr', top=None):
    """Four walls. Openings of f and b are placed by x, those of l and r by the depth behind z1."""
    if m.lod == 2 and y0 < .6: y0 = -2.5
    for c, pos, ws in (('f', z1, f), ('b', z0, b), ('l', x0, l), ('r', x1, r)):
        if c not in sides: continue
        s = F(m, c, pos, z1); a0, a1 = sorted((s.at((x0, 0, z0)), s.at((x1, 0, z1)))); s.wall(a0, a1, y0, y1, mat, col, par, [(s.t(w[0]),) + tuple(w[1:]) for w in ws], fr, rec)
    if top: m.poly([(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], top)
def flat(m, x0, x1, z0, z1, y, h=.35, th=.12, mat='CONCRETE', col=(.55, .55, .53), par=0, cap=None): # flat roof behind a parapet
    m.w = 2; m.poly([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], 'ROOF'); m.w = 1
    if m.lod == 2: [F(m, c, p).quad(*q, y - .02, y + h, 0, mat, col, par, 2) for c, p, q in (('f', z1, (x0, x1)), ('b', z0, (-x1, -x0)), ('l', x0, (z0, z1)), ('r', x1, (-z1, -z0)))]; return
    for q in ((x0, x1, z1 - th, z1), (x0, x1, z0, z0 + th), (x0, x0 + th, z0 + th, z1 - th), (x1 - th, x1, z0 + th, z1 - th)): m.bx(q[0], q[1], y - .02, y + h, q[2], q[3], mat, col, par, 'd'); m.bx(q[0] - .03 * (q[0] == x0), q[1] + .03 * (q[1] == x1), y + h, y + h + .04, q[2] - .03 * (q[2] == z0), q[3] + .03 * (q[3] == z1), 'METAL', cap or (.50, .50, .49))
def roof(m, x0, x1, z0, z1, y, rise, over=.55, kind='tile', col=GREYTILE, form='gable', axis='x', infill=('SIDING', WHITE, 1), og=None, ends=True, wood=(.20, .15, .12), soffit=(.74, .72, .68), gutter=True):
    """Pitched roof over the rectangle, ridge along axis. kind tile, metal (standing seams) or slate; form gable, hip or iri (hip and gable)."""
    q = H(m.lod); L, B = ((x1 - x0) / 2, (z1 - z0) / 2) if axis == 'x' else ((z1 - z0) / 2, (x1 - x0) / 2); og = min(over, .45) if og is None else og; og = over if form != 'gable' else og; X, run = L + og, B + over; sl = rise / B; ye = -over * sl; yt = rise; k = math.hypot(1, sl); th = .12; mat, par = {'tile': ('KAWARA', 1), 'metal': ('METAL', 0), 'slate': ('KAWARA', 0)}[kind]; Y = lambda z: ye + (run - abs(z)) * sl; rc = tuple(c * .8 for c in col); hx = min(run, X - .2)
    def up(pts, s, end=False): q.w = 4; q.poly(pts if s > 0 else pts[::-1], mat, col, par, [((-p[2] * (1 if p[0] > 0 else -1), (X - abs(p[0])) * k * run / hx) if end else (p[0] * s, (run - abs(p[2])) * k)) for p in (pts if s > 0 else pts[::-1])]); q.w = 1
    g = run * .5
    for s in (1, -1):
        if form == 'gable': up([(-X, ye, s * run), (X, ye, s * run), (X, yt, 0), (-X, yt, 0)], s)
        elif form == 'hip': up([(-X, ye, s * run), (X, ye, s * run), (X - hx, yt, 0), (-X + hx, yt, 0)], s); up([(s * X, ye, run), (s * X, ye, -run), (s * (X - hx), yt, 0)], s, True)
        else: gx = X - g; up([(-X, ye, s * run), (X, ye, s * run), (gx, Y(run - g), s * (run - g)), (gx, yt, 0), (-gx, yt, 0), (-gx, Y(run - g), s * (run - g))], s); up([(s * X, ye, run), (s * X, ye, -run), (s * gx, Y(run - g), -(run - g)), (s * gx, Y(run - g), run - g)], s, True); w = [(s * gx - s * .02, Y(run - g), run - g), (s * gx - s * .02, Y(run - g), -(run - g)), (s * gx - s * .02, yt, 0)]; q.poly(w if s > 0 else [w[1], w[0], w[2]], *infill)
    if form == 'gable':
        for s in (1, -1):
            p = [(s * L, -.02, B), (s * L, -.02, -B), (s * L, yt - .03, 0)]; q.w = 3; infill and q.poly(p if s > 0 else [p[1], p[0], p[2]], *infill, uv=[(a[2], a[1]) for a in (p if s > 0 else [p[1], p[0], p[2]])]); q.w = 1
            for e in (1, -1): b = [(s * X, ye - th * 1.5, e * run), (s * X, yt - th * 1.5, 0), (s * X, yt, 0), (s * X, ye, e * run)]; q.poly(b if s * e < 0 else b[::-1], 'WOOD', wood)
            if m.lod < 2: b = [(-X, ye - th, s * run), (X, ye - th, s * run), (X, yt - th, 0), (-X, yt - th, 0)]; q.poly(b[::-s], 'CONCRETE', soffit)
    elif m.lod < 2: q.poly([(-X, ye - th, -run), (X, ye - th, -run), (X, ye - th, run), (-X, ye - th, run)], 'CONCRETE', soffit)
    if m.lod < 2:
        for s in (1, -1):
            q.box((0, ye - th / 2, s * (run - .01)), (X, th / 2, .015), 'WOOD', wood)
            if form != 'gable': q.box((s * (X - .01), ye - th / 2, 0), (.015, th / 2, run - .03), 'WOOD', wood)
            if gutter: q.cyl((-X, ye - .05, s * (run + .06)), (X, ye - .07, s * (run + .06)), .055, .055, 6, 'METAL', (.48, .45, .41)); form != 'gable' and q.cyl((s * (X + .06), ye - .06, -run), (s * (X + .06), ye - .06, run), .055, .055, 6, 'METAL', (.48, .45, .41))
        top = X if form == 'gable' else X - hx if form == 'hip' else X - g
        if kind == 'tile': q.box((0, yt + .05, 0), (top, .09, .11), mat, rc); q.cyl((-top, yt + .15, 0), (top, yt + .15, 0), .075, .075, 6, mat, rc); [q.box((s * top, yt + .11, 0), (.05, .19, .17), mat, rc) for s in (1, -1)]
        else: q.box((0, yt + .01, 0), (top + .01, .03, .12), 'METAL', rc)
        if form != 'gable':
            for sx in (1, -1):
                for sz in (1, -1): q.cyl((sx * X, ye + .04, sz * run), (sx * (X - hx), yt + .04, 0) if form == 'hip' else (sx * (X - g), Y(run - g) + .04, sz * (run - g)), .085 if kind == 'tile' else .04, .085 if kind == 'tile' else .04, 5, mat, rc); form == 'iri' and q.cyl((sx * (X - g), Y(run - g) + .04, sz * (run - g)), (sx * (X - g), yt + .04, 0), .085, .085, 5, mat, rc)
        if m.lod == 0 and kind == 'tile':
            if form == 'gable': [q.cyl((s * (X - .07), ye + .04, e * run), (s * (X - .07), yt + .04, 0), .07, .07, 6, mat, rc) for s in (1, -1) for e in (1, -1)]
            if ends:
                n = int(2 * X / .27)
                for i in range(n):
                    x = -X + (i + .5) * 2 * X / n
                    for s in (1, -1): q.mesh([(x + math.cos(a) * .062, ye + .012 + math.sin(a) * .062, s * (run + .02)) for a in (.3, 1.57, 2.84, 3.9, 5.5)], [(0, 1, 2, 3, 4)[::s]], mat, rc)
        if m.lod == 0 and kind == 'metal':
            n = max(2, round(2 * X / .45))
            for i in range(n + 1):
                x = -X + .02 + (2 * X - .04) * i / n; t = 0 if form == 'gable' or abs(x) < X - hx else (abs(x) - (X - hx)) / hx * run
                for s in (1, -1):
                    if t < run - .1: a, b = (x, ye, s * run), (x, Y(t), s * t); q.mesh([(x - .014, a[1], a[2]), (x, a[1] + .04, a[2]), (x + .014, a[1], a[2]), (x - .014, b[1], b[2]), (x, b[1] + .04, b[2]), (x + .014, b[1], b[2])], [(0, 1, 4, 3), (1, 2, 5, 4)], 'METAL', rc)
    m.add(q, ((x0 + x1) / 2, y, (z0 + z1) / 2), 0 if axis == 'x' else pi / 2); return y + rise
def shed(m, x0, x1, z0, z1, yb, yf, col=(.42, .42, .42), kind='metal', th=.07, seams=True): # single slope from the back (yb) down to the front (yf)
    k = math.hypot(z1 - z0, yb - yf) / (z1 - z0); mat, par = {'tile': ('KAWARA', 1), 'metal': ('METAL', 0), 'slate': ('KAWARA', 0), 'rust': ('RUST', 1), 'sheet': ('SIDING', 4)}[kind]; m.w = 3; m.poly([(x0, yf, z1), (x1, yf, z1), (x1, yb, z0), (x0, yb, z0)], mat, col, par, [(x0, 0), (x1, 0), (x1, (z1 - z0) * k), (x0, (z1 - z0) * k)]); m.w = 1
    if m.lod == 2: return
    m.poly([(x0, yf - th, z1), (x0, yb - th, z0), (x1, yb - th, z0), (x1, yf - th, z1)], 'METAL', tuple(c * .8 for c in col)); m.poly([(x0, yf - th, z1), (x1, yf - th, z1), (x1, yf, z1), (x0, yf, z1)], 'METAL', col); m.poly([(x1, yb - th, z0), (x0, yb - th, z0), (x0, yb, z0), (x1, yb, z0)], 'METAL', col)
    for x, s in ((x0, -1), (x1, 1)): m.poly([(x, yf - th, z1), (x, yb - th, z0), (x, yb, z0), (x, yf, z1)][::s], 'METAL', col)
    if m.lod == 0 and kind in ('metal', 'rust', 'sheet') and seams:
        n = max(2, round((x1 - x0) / (.45 if kind == 'metal' else .16)))
        for i in range(n + 1): x = x0 + .015 + (x1 - x0 - .03) * i / n; m.mesh([(x - .014, yf, z1), (x, yf + .035, z1), (x + .014, yf, z1), (x - .014, yb, z0), (x, yb + .035, z0), (x + .014, yb, z0)], [(0, 1, 4, 3), (1, 2, 5, 4)], mat if kind != 'metal' else 'METAL', col, par)
def lot(m, x0, x1, z0, z1, y=.06, kind='gravel'): # the ground of a plot, with a skirt because the land may slope
    mat, col = {'gravel': ('TERRAIN', (0, 1, 0)), 'grass': ('TERRAIN', (.2, 0, 0)), 'concrete': ('CONCRETE', (.44, .44, .42)), 'paving': ('STONE', (.62, .60, .56))}[kind]; m.w = 2; m.poly([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], mat, col, 2 if mat == 'STONE' else 0); m.w = .6; m.bx(x0, x1, -2.5, y - .001, z0, z1, 'CONCRETE', (.42, .42, .40), 0, 'ud'); m.w = 1
def solar(m, x0, x1, z0, y0, z1, y1, n): # panels lying on a slope, from the upper edge (z0, y0) to the lower (z1, y1)
    d = V(0, y1 - y0, z1 - z0).normalized(); u = V(0, d.z, -d.y) * (.10 if d.z > 0 else -.10); m.w = 2
    for k in range(n): p, q = x0 + (x1 - x0) * k / n + .015, x0 + (x1 - x0) * (k + 1) / n - .015; m.poly([V(p, y1, z1) + u, V(q, y1, z1) + u, V(q, y0, z0) + u, V(p, y0, z0) + u], 'METAL', (.025, .035, .075)); m.lod == 0 and [m.poly([V(e - .008, y1, z1) + u * 1.2, V(e + .008, y1, z1) + u * 1.2, V(e + .008, y0, z0) + u * 1.2, V(e - .008, y0, z0) + u * 1.2], 'METAL', (.4, .42, .45)) for e in (p, q)]
    m.w = 1
    if m.lod < 2: m.poly([V(x0, y1, z1), V(x1, y1, z1), V(x1, y1, z1) + u, V(x0, y1, z1) + u], 'METAL', (.35, .36, .38))

# ------------------------------------------------------------ things in front of the house
def step(m, x0, x1, z1, ys, z0=0, col=(.52, .51, .48), mat='CONCRETE'): # steps to a door: heights from the lowest
    for k, y in enumerate(ys): m.bx(x0 - .0, x1 + .0, -.6 if k == 0 else ys[k - 1] - .02, y, z0, z0 + (z1 - z0) * (1 - k / len(ys)), mat, tuple(c + .01 * k for c in col), 0, 'db')
def leaves(m, c, rad, n, size, col=(.40, .55, .27), seed=1): # a cushion of leaves around a dark core
    r = dice(seed, c[0], c[2]); c = V(*c); rad = V(*rad); k = 6; col = tuple(q * .84 for q in col); n = int(n * 1.7); size *= 1.45; e_ = .66 if not m.lod else .86; L = [(math.cos(e), math.sin(e)) for e in (-.75, .1, .85)]; vs = [c + V(math.cos(a * 6.283 / k) * p * rad.x, s * rad.y, math.sin(a * 6.283 / k) * p * rad.z) * e_ for p, s in L for a in range(k)] + [c + V(0, rad.y * e_, 0)]; dk = tuple(q * (.60 if not m.lod else .92) for q in col); m.w = 3
    m.mesh(vs, [(j * k + a, j * k + (a + 1) % k, (j + 1) * k + (a + 1) % k, (j + 1) * k + a)[::-1] for j in range(2) for a in range(k)] + [(2 * k + (a + 1) % k, 2 * k + a, 3 * k) for a in range(k)], 'LEAF', dk, 0, bool(m.lod)); m.w = 1
    if m.lod == 2: return
    vv, ff, cc = [], [], []
    for i in range(n if not m.lod else n // 5):
        o = V(r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)).normalized()
        if o.y < -.45: o.y = -o.y
        p = c + V(o.x * rad.x, o.y * rad.y, o.z * rad.z) * r.uniform(.70, 1.02); d = V(r.uniform(-1, 1), r.uniform(-.9, .6), r.uniform(-1, 1)); d = (d - o * d.dot(o) * .8 + o * .25).normalized(); w = d.cross(o + V(.01, .02, .03)).normalized(); s = size * r.uniform(.7, 1.35) * (1 if not m.lod else 2.2); g = r.choice((.72, .86, 1, 1.12)) * (.84 + .22 * o.y); m.poly([p - d * s * .5, p + w * s * .30, p + d * s * .6, p - w * s * .30], 'LEAF', tuple(round(min(1, q * g), 2) for q in col))
def tree(m, x, z, h, rad, y=0, col=(.42, .55, .27), n=260, seed=1, pads=5): # small garden tree
    r = dice(seed, x, z); bark = (.30, .24, .19); top = V(x + r.uniform(-.2, .2), y + h * .62, z + r.uniform(-.15, .15)); m.cyl((x, y - .3, z), tuple(top), .05 + h * .010, .035, 6, 'WOOD', bark, 0, False); leaves(m, (top.x, y + h * .78, top.z), (rad * .62, h * .22, rad * .62), n // 3, .17, col, seed)
    for k in range(pads): a = k * 6.283 / pads + r.uniform(-.4, .4); q = V(x + math.cos(a) * rad * .62, y + h * r.uniform(.48, .68), z + math.sin(a) * rad * .62); m.cyl(tuple(top - V(0, h * .22, 0)), tuple(q), .03, .015, 4, 'WOOD', bark, 0, False); leaves(m, tuple(q), (rad * .46, h * .12, rad * .46), n * 2 // 3 // pads, .17, col, seed + k)
def niwaki(m, x, z, h, y=0, seed=3): # clipped garden pine: bent trunk with flat cushions
    r = dice(seed, x, z); p = V(x, y - .2, z); bark = (.27, .21, .17); s = 1
    for k in range(4): q = p + V(s * r.uniform(.12, .30), h * .25, r.uniform(-.15, .15)); m.cyl(tuple(p), tuple(q), .09 - k * .016, .075 - k * .016, 6, 'WOOD', bark, 0, False); s = -s; p = q; e = q + V(s * r.uniform(.35, .6) * (1 - k * .2), .05, r.uniform(-.3, .3)); k and m.cyl(tuple(q), tuple(e), .03, .02, 4, 'WOOD', bark, 0, False); leaves(m, tuple(e if k < 3 else q + V(0, .1, 0)), (.62 - k * .09, .17, .55 - k * .08), 46, .13, (.30, .43, .25), seed + k)
def pot(m, x, z, s=1.0, y=0, seed=0):
    r = dice(seed, x, z); c = r.choice([(.50, .25, .16), (.60, .58, .54), (.18, .20, .24), (.42, .22, .14), (.72, .71, .68)]); m.cyl((x, y, z), (x, y + .26 * s, z), .10 * s, .14 * s, 8, 'METAL', c); f = r.random(); col = r.choice([(.40, .56, .26), (.34, .50, .28), (.50, .60, .28)]); leaves(m, (x, y + (.42 if f < .6 else .62) * s, z), (.20 * s, .20 * s if f < .6 else .36 * s, .20 * s), 16, .13 * s, col, seed)
    if m.lod == 0 and f > .35: k = r.choice([(.80, .30, .42), (.86, .80, .82), (.84, .60, .16), (.62, .34, .74)]); [m.box((x + r.uniform(-.17, .17) * s, y + r.uniform(.46, .66) * s, z + r.uniform(.02, .18) * s), (.022, .02, .022), 'SIDING', k, 6, r.random()) for _ in range(6)]
def pots(m, x0, x1, z, n, y=0, seed=1):
    if m.lod == 2: return
    r = dice(seed, x0, z)
    for k in range(n): pot(m, x0 + (x1 - x0) * (k + .5) / n + r.uniform(-.05, .05), z + r.uniform(-.07, .10), r.uniform(.75, 1.35), y, seed + k)
def bike(m, x, z, rot, col=(.45, .05, .05), y=0): # shopping bicycle with a basket, on its stand
    if m.lod == 2: return
    b = H(m.lod); T = lambda p, r, c, mat='METAL': b.tube([V(*q) for q in p], r, 4, mat, c); dk = (.05, .05, .05); L = m.lod; n = 14 if not L else 7
    for zz in (-.52, .52):
        vs = [V(e, .33 + math.sin(6.283 * k / n) * q, zz + math.cos(6.283 * k / n) * q) for k in range(n) for e, q in ((-.018, .335), (.018, .335), (0, .295))]; b.mesh(vs, [(k * 3 + i, k * 3 + (i + 1) % 3, (k + 1) % n * 3 + (i + 1) % 3, (k + 1) % n * 3 + i) for k in range(n) for i in range(3)], 'RUBBER', WHITE, 1)
        if not L: [b.poly([V(.0, .33 + math.sin(a + e) * q, zz + math.cos(a + e) * q) for q, e in ((.02, -.15), (.30, -.012), (.30, .012), (.02, .15))], 'GALV') for a in [k * .785 for k in range(8)]]; T([(0, .33 + math.sin(k * .52) * .365, zz + math.cos(k * .52) * .365) for k in range(1, 6)], .02, col)
    T([(0, .33, -.52), (0, .30, -.08), (0, .46, .30), (0, .82, .40)], .018, col); T([(0, .30, -.08), (0, .82, -.22)], .016, col); T([(0, .33, .52), (0, .98, .36)], .015, col); T([(-.26, 1.0, .18), (-.2, 1.02, .34), (.2, 1.02, .34), (.26, 1.0, .18)], .011, (.7, .7, .7)); T([(-.03, .3, -.5), (-.14, .02, -.62)], .012, STEEL); b.box((0, .86, -.24), (.09, .035, .13), 'RUBBER', dk, 1); b.box((0, .70, -.55), (.07, .012, .18), 'GALV')
    for q in (((-.17, .72, .50), (.17, .72, .74)),): b.box((0, .84, .63), (.17, .12, .13), 'METAL', (.28, .28, .28), 0, 0, 'u'); L == 0 and b.box((0, .79, .63), (.155, .10, .115), 'METAL', (.10, .10, .10))
    m.add(b, (x, y, z), rot)
def crates(m, x, z, n=3, col=(.72, .52, .05), y=0, rot=.1):
    for k in range(n): m.box((x + .01 * (k % 2), y + .15 + k * .30, z), (.22, .14, .18), 'METAL', col, 0, rot + k * .05); m.lod == 0 and m.box((x + .01 * (k % 2), y + .16 + k * .30, z), (.225, .04, .185), 'METAL', tuple(c * .4 for c in col), 0, rot + k * .05, 'ud')
def vend(m, x, z, i=0, rot=0, y=0): # drinks vending machine
    q = H(m.lod); col = [(.84, .85, .87), (.72, .05, .05), (.06, .16, .45)][i]; q.bx(-.5, .5, y + .06, y + 1.83, -.36, .34, 'METAL', col, 0, 'd'); q.w = 6; q.poly([(-.46, y + .10, .36), (.46, y + .10, .36), (.46, y + 1.78, .36), (-.46, y + 1.78, .36)], 'SIGN', WHITE, 34, sign_uv(4, i % 2)); q.w = 1
    if not m.lod: q.bx(-.5, .5, y + 1.78, y + 1.83, .34, .40, 'METAL', col); [q.bx(s * .48 - .02, s * .48 + .02, y + .06, y + 1.78, .34, .39, 'METAL', col) for s in (-1, 1)]; q.bx(-.36, .36, y + .20, y + .40, .365, .385, 'METAL', (.05, .05, .05)); [q.bx(s * .4 - .06, s * .4 + .06, y, y + .06, -.3, .3, 'METAL', DARK) for s in (-1, 1)]
    m.add(q, (x, 0, z), rot)
def antenna(m, x, y, z, h=2.0):
    if m.lod: return
    m.cyl((x, y - .3, z), (x, y + h, z), .02, .018, 5, 'GALV'); m.box((x, y + h - .12, z), (.011, .011, .62), 'GALV'); [m.box((x, y + h - .12, z - .58 + k * .165), (.34 - .024 * k, .006, .006), 'GALV') for k in range(8)]; [m.cyl((x, y + h * .55, z), (x + a, y - .25, z + b), .004, .004, 3, 'GALV') for a, b in ((.7, .5), (-.7, .5), (0, -.8))]
def mailbox(m, x, z, y=1.05, col=(.55, .06, .04)): m.box((x, y, z), (.17, .13, .09), 'METAL', col); m.lod == 0 and m.box((x, y + .06, z + .095), (.12, .012, .01), 'METAL', DARK)
def blockwall(m, x0, x1, z, h=1.5, th=.06, holes=True, col=(.53, .53, .50), face='z'): # concrete block wall with joints, pierced blocks and a cap; runs along x (face z) or along z (face x: x0, x1 are z, z is x)
    q = H(m.lod); q.bx(x0, x1, -2.5, h, -th, th, 'CONCRETE', col, 0, 'd'); q.bx(x0, x1, h, h + .06, -th - .025, th + .025, 'CONCRETE', tuple(c * .92 for c in col))
    if not m.lod:
        n = int(h / .2)
        for s in (1, -1):
            f = F(q, 'fb'[s < 0], s * th); a0, a1 = (x0, x1) if s > 0 else (-x1, -x0)
            for k in range(1, n + 1): k * .2 < h - .05 and f.quad(a0, a1, k * .2 - .006, k * .2 + .006, .004, 'CONCRETE', tuple(c * .55 for c in col))
            for k in range(1, int((x1 - x0) / .4)): [f.quad(a0 + k * .4 - .005, a0 + k * .4 + .005, 0, h, .004, 'CONCRETE', tuple(c * .62 for c in col))]
            if holes:
                for k in range(1, int((x1 - x0) / .4), 3): p = a0 + k * .4 + .2; y = n * .2 - .32; f.box(p - .17, p + .17, y - .08, y + .08, -.01, .006, 'METAL', (.05, .05, .05)); [f.box(p + e - .012, p + e + .012, y - .08, y + .08, 0, .02, 'CONCRETE', col, 0, 'bud') for e in (-.09, 0, .09)]
    m.add(q, (0, 0, z) if face == 'z' else (z, 0, 0), 0 if face == 'z' else -pi / 2)
def hedge(m, x0, x1, z0, z1, y0, y1, col=(.34, .47, .25), n=None, size=.20, seed=4): # clipped hedge for models that are not plants: a dark box under real leaves
    col = tuple(q * .84 for q in col); m.w = 3; m.bx(x0 + .04, x1 - .04, y0, y1 - .04, z0 + .04, z1 - .04, 'LEAF', tuple(c * .66 for c in col) if not m.lod else tuple(c * .9 for c in col), 0, 'd'); m.w = 1
    if m.lod: return
    r = dice(seed, x0, z0); A_ = [((x1 - x0) * (y1 - y0), 'f'), ((x1 - x0) * (y1 - y0), 'b'), ((z1 - z0) * (y1 - y0), 'l'), ((z1 - z0) * (y1 - y0), 'r'), ((x1 - x0) * (z1 - z0), 'u')]; tot = sum(a for a, _ in A_); n = n or int(tot * 55)
    for i in range(n):
        s = r.choices([k for _, k in A_], [a for a, _ in A_])[0]; p = V(r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(z0, z1)); o = {'f': V(0, 0, 1), 'b': V(0, 0, -1), 'l': V(-1, 0, 0), 'r': V(1, 0, 0), 'u': V(0, 1, 0)}[s]
        if s == 'f': p.z = z1
        elif s == 'b': p.z = z0
        elif s == 'l': p.x = x0
        elif s == 'r': p.x = x1
        else: p.y = y1
        d = (V(r.uniform(-1, 1), r.uniform(-.4, 1), r.uniform(-1, 1)) + o * .5).normalized(); w = d.cross(o + V(.02, .01, .03)).normalized(); s = size * r.uniform(.7, 1.3); g = r.choice((.75, .9, 1.02, 1.15)); m.poly([p - d * s * .5, p + w * s * .32, p + d * s * .5, p - w * s * .32], 'LEAF', tuple(round(q * g, 2) for q in col))
def stair(m, x0, x1, z0, z1, y0, y1, col=(.42, .44, .44), rail='fb', axis=1, solid=False): # outside stair, climbs from x0 (y0) to x1 (y1), between z0 and z1
    n = max(3, round((y1 - y0) / .19)); s = 1 if x1 > x0 else -1; dx, dy = (x1 - x0) / n, (y1 - y0) / n; mat = 'CONCRETE' if solid else 'METAL'
    if m.lod == 2: m.poly([(x0, y0, z1), (x1, y1, z1), (x1, y1, z0), (x0, y0, z0)], mat, col); return
    for z in (z0, z1): p = [(x0, y0 - .02, z), (x0 + s * .3, y0 - .02, z), (x1, y1 - .28, z), (x1, y1 + .02, z), (x1 - s * .02, y1 + .02, z), (x0, y0 + .18, z)] if not solid else [(x0, y0 - .3, z), (x1, y0 - .3 if solid == 2 else y1 - .4, z), (x1, y1, z), (x0, y0 + dy, z)]; m.poly(p[::1 if (z == z1) == (s > 0) else -1], mat, col)
    if m.lod: m.poly([(x0, y0 + .1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y0 + .1, z0)][::s], mat, col)
    else: [m.bx(min(x0 + dx * k, x0 + dx * (k + 1)) - .01, max(x0 + dx * k, x0 + dx * (k + 1)) + .015, y0 + dy * (k + 1) - (.04 if not solid else dy + .1), y0 + dy * (k + 1), z0, z1, mat, col, 0, '' if not solid else 'd') for k in range(n)]
    for c in rail:
        z = z1 if c == 'f' else z0; [m.cyl((x0, y0 + .15 + h, z), (x1, y1 + h, z), .02, .02, 5, 'METAL', col) for h in (.95, .5)]
        for k in range(0, n + 1, 2 if not m.lod else 4): x, y = x0 + dx * k, y0 + dy * k; m.box((x, y + .5, z), (.011, .5, .011), 'METAL', col, 0, 0, 'ud')
def ground_light(m, x, z, y=.3): m.cyl((x, 0, z), (x, y, z), .05, .05, 7, 'METAL', DARK); m.cyl((x, y, z), (x, y + .07, z), .05, .05, 7, 'EMISSIVE', WARM, 60)

EXTENT = {}; REPORT = []
def put(name, make, kind, hx, hz, tags='', cls='house', h=None, boxes=None, far=None, centre=False, bevel=.012, lods=None, plant=False, lights=None, weight=1.0, breaks=0):
    """Builds the levels inside their limits, bevels the closest one if the limit allows it, and compares the size with the numbers given."""
    if ONLY and not any(name.startswith(o) for o in ONLY): return
    lods = lods or (3 if kind != 'prop' else 2); lim = LIMITS[cls]
    def level(l): m = H(l); make(m); return m
    near = fit(level(0), lim[0] - 40)
    if bevel:
        emit('test', near, bevel, 1, leaf=plant); n = len(A.OUT[-1][2]) // 3; A.OUT.pop()
        if n > lim[0]: bevel = 0
    v = near.v; big = [near.v[i].y for f in near.f for i in f[0] if (near.v[f[0][1]] - near.v[f[0][0]]).cross(near.v[f[0][2]] - near.v[f[0][0]]).length > .09]; h = h or (max(p.y for p in v) if kind == 'prop' else max(big)); lx, ux, lz, uz = min(p.x for p in v), max(p.x for p in v), min(p.z for p in v), max(p.z for p in v)
    model(name, lambda l: near if l == 0 else fit(level(l), lim[l]), kind, hx, hz, h, lods=lods, far=far or (None if kind == 'prop' else (50, 240, 4000)), boxes=boxes, lights=(near.lights if lights is None else lights)[:4], centre=centre, plant=plant, bevel=bevel, tags=tags, weight=weight, breaks=breaks)
    back, front = (-hz, hz) if centre else (-2 * hz, 0); t = [len(o[2]) // 3 for o in A.OUT[-lods:]]; print(f"SIZE {name:14s} {2 * hx:.1f} x {2 * hz:.1f} x {h:.1f}  tris {'/'.join(map(str, t))}  tags {tags or '-'}  over l {-hx - lx:.2f} r {ux - hx:.2f} front {uz - front:.2f} back {back - lz:.2f}{'  <-- TOO FAR OUT' if max(-hx - lx, ux - hx, uz - front, back - lz) > 1.5 else ''}{'  <-- TOO MANY' if any(a > b for a, b in zip(t, lim)) else ''}{'' if bevel else '  no bevel'}")

# ============================================================ A) ordinary houses and small buildings
def hip80(m): # two storeys of 1983: hip roof in grey tile, a skirt roof between the floors, steel balcony with washing
    x0, x1, z0, z1 = -4.5, 4.5, -8.0, -.6; base(m, x0, x1, z0, z1)
    body(m, x0, x1, z0, z1, .42, 5.75, 'SIDING', WHITE, 1, fr=ALU, f=[(-2.75, .45, 1.6, 2.0, 'T'), (.0, 1.35, .8, 1.1, 'gh'), (2.6, .5, 2.6, 1.9, 's'), (-2.9, 3.95, 1.7, 1.1, 'sr'), (.9, 3.5, 1.7, 1.75, 's'), (3.2, 3.5, 1.7, 1.75, 's')], b=[(-3, 1.2, 1.2, .9, 'g'), (0, 1.3, .7, .7, 'g'), (2.6, .9, 1.7, 1.2, 's'), (-2, 3.9, 1.7, 1.1, 'r'), (2.5, 3.9, 1.2, 1.1, 'r')], l=[(1.8, 1.2, 1.2, 1.1, 'sg'), (5.3, 1.4, .7, .7, 'g'), (2.0, 3.9, 1.2, 1.1, 'h'), (5.4, 3.9, .7, 1.1, 'h')], r=[(1.5, 1.2, 1.2, 1.1, 's'), (4.6, 1.5, .6, .6, 'g'), (2.2, 3.9, 1.2, 1.1, 'h'), (5.6, 4.1, .7, .8, 'h')])
    roof(m, x0, x1, z0, z1, 5.75, 1.95, .62, 'tile', GREYTILE, 'hip'); f = F(m, 'f', z1); shed(m, x0 - .3, -.9, z1 - .02, z1 + 1.25, 3.25, 2.78, GREYTILE, 'tile'); m.bx(-1.25, -1.13, .2, 2.75, z1 + .98, z1 + 1.10, 'WOOD', TIMBER)
    f.balcony(-.55, 4.3, 3.3, 1.15, 'bars', (.52, .53, .53), wash=.8, post=True); f.futon(3.6, 4.35, 1.15, 1.1, (.72, .52, .50)); step(m, -3.75, -1.7, .35, (.18, .36), z1); f.lamp(-1.55, 2.1); mailbox(m, -1.35, z1 + 1.2); pots(m, -.6, 1.2, z1 + .45, 4, 0, 3); bike(m, 3.6, z1 + .62, 1.45, (.10, .16, .35)); F(m, 'r', x1, z1).kit('pipe@.35 meter@.8 vent@3.2,2.7 ac@6.2 gas@3.4 vent@5,5.2', 5.6); F(m, 'l', x0, z1).kit('pipe@6.9 ac@3.7 heater@6.4 vent@4.4,2.7 dish@.9,4.6', 5.6); f.bracket(-4.1, 5.2); f.pipe(4.38, 5.6)
    antenna(m, 1.6, 7.5, -4.3)
put('sb80hip', hip80, 'suburb', 4.6, 4.1, 'small,garden')

def brick90(m): # 1994: brown brick tiles below, light render above, slate gable to the street, bay window
    x0, x1, z0, z1 = -4.8, 4.8, -8.4, -.4; base(m, x0, x1, z0, z1); br = (.62, .43, .33)
    body(m, x0, x1, z0, z1, .42, 3.05, 'SIDING', br, 5, fr=BRONZE, f=[(-.55, .45, 1.0, 2.1, 'D'), (-3.1, .9, 1.7, 1.5, 's')], b=[(-2.5, 1.2, 1.2, 1), (1.5, .5, 1.7, 2, 's')], l=[(1.7, 1.1, .5, 1.3), (4.8, 1.1, 1.2, 1.1, 's')], r=[(2, 1.2, 1.2, 1, 'g'), (5.4, 1.4, .6, .6, 'g')])
    body(m, x0, x1, z0, z1, 3.05, 5.7, 'SIDING', WHITE, 3, fr=BRONZE, f=[(-2.9, 3.35, 1.7, 1.9, 's'), (.25, 4.1, .5, .9, 'h')], b=[(-2.5, 3.9, 1.2, 1.1), (2, 3.9, 1.2, 1.1)], l=[(2, 3.9, .7, 1.1, 'h'), (5.5, 3.9, 1.2, 1.1, 'h')], r=[(1.4, 3.7, .5, 1.3), (5, 3.9, 1.2, 1.1, 'h')]); [F(m, c, p).box(*q, 2.98, 3.14, 0, .045, 'METAL', BRONZE) for c, p, q in (('f', z1, (x0, x1)), ('r', x1, (-z1, -z0)), ('l', x0, (z0, z1)))]
    roof(m, x0, x1, z0, z1, 5.7, 2.4, .5, 'slate', (.15, .14, .14), 'gable', infill=('SIDING', WHITE, 3)); p0, p1, pz = 1.3, 4.45, z1 + .95; base(m, p0, p1, z1 - .1, pz) # front gable with bay
    body(m, p0, p1, z1 - .1, pz, .42, 3.05, 'SIDING', br, 5, fr=BRONZE, f=[(2.85, .55, 2.5, 2.0, 's')], sides='flr'); body(m, p0, p1, z1 - .1, pz, 3.05, 5.7, 'SIDING', WHITE, 3, fr=BRONZE, f=[(2.85, 3.75, 1.8, 1.4)], sides='flr'); roof(m, p0, p1, -4.6, pz, 5.7, 1.35, .42, 'slate', (.15, .14, .14), 'gable', 'z', infill=('SIDING', WHITE, 3))
    f = F(m, 'f', z1); g = F(m, 'f', pz); [g.box(a - .06, a + .06, 5.75, 6.3, 0, .05, 'WOOD', (.25, .16, .11)) for a in (2.55, 2.85, 3.15)]; g.box(p0 + .05, p1 - .05, 5.62, 5.76, 0, .05, 'WOOD', (.25, .16, .11)); f.balcony(-4.1, -1.5, 3.32, 1.05, 'panel', br, 5, wash=.6); f.canopy(-1.35, 1.25, 2.78, 1.0, .12, BRONZE); m.bx(-1.28, -1.16, 0, 2.78, z1 + .82, z1 + .94, 'METAL', BRONZE); step(m, -1.4, 1.2, .3, (.16, .32), z1, (.50, .40, .34)); f.lamp(.25, 2.15); f.box(.14, .36, 1.5, 1.62, 0, .03, 'ROCK'); mailbox(m, .7, z1 + .12, 1.15, (.25, .25, .26)); pots(m, 1.5, 4.3, .72, 5, 0, 9)
    F(m, 'r', x1, z1).kit('pipe@.3 meter@.8 ac@3.6 gas@4.4 vent@4.6,2.6 vent@2.9,5.1 lpg@6.6', 5.5); F(m, 'l', x0, z1).kit('ac@3 pipe@7.7 vent@3.4,2.6 heater@6.7 dish@1,4.7', 5.5); f.bracket(-4.5, 5.0); leaves(m, (-3.6, .45, .1), (.95, .5, .36), 60, .16, (.36, .50, .26))
put('sb90brick', brick90, 'suburb', 4.9, 4.3, 'small,garden')

def narrow3(m): # three storeys on a tiny plot, car space underneath
    x0, x1, z0, z1 = -2.7, 2.7, -10.4, 0; lot(m, x0, x1, z0, z1, .05, 'concrete'); body(m, x0 + .02, x1 - .02, z0, -5.2, .05, 2.75, 'SIDING', (.80, .78, .74), 5, f=[(-1.4, .15, .9, 2.1, 'Dk')], r=[(2.5, 1.3, .7, .7, 'g')], l=[(3, 1.3, .7, .7, 'g')], b=[(0, 1, 1.2, 1)]); m.bx(x1 - .34, x1, -2.5, 2.75, z1 - 1.5, z1, 'SIDING', (.80, .78, .74), 5); m.bx(x0, x0 + .30, -2.5, 2.75, z1 - .30, z1, 'CONCRETE', CON); m.poly([(x0, 2.74, z0), (x1, 2.74, z0), (x1, 2.74, z1), (x0, 2.74, z1)], 'CONCRETE', (.72, .71, .68))
    body(m, x0, x1, z0, z1, 2.75, 8.3, 'SIDING', WHITE, 0, f=[(-1.3, 3.05, 1.7, 2.0), (1.35, 3.7, 1.2, 1.2, 'h'), (-1.3, 6.1, 1.7, 1.3, 'r'), (1.35, 6.3, .5, 1.1)], b=[(-1.2, 3.8, 1.2, 1.1), (1.2, 6.4, 1.2, 1.1, 'r')], l=[(1.6, 3.9, .7, 1.1, 'h'), (5, 3.8, 1.2, 1.1, 'h'), (8.6, 4, .7, .8, 'g'), (2.4, 6.5, .7, 1.1, 'h'), (7, 6.5, 1.2, 1.1, 'h')], r=[(2.6, 3.9, .5, 1.3), (6.2, 3.9, 1.2, 1.1, 'h'), (9, 4, .6, .6), (3.4, 6.5, 1.2, 1.1, 'h'), (7.8, 6.6, .7, .8, 'h')])
    f = F(m, 'f', z1); f.box(.35, 2.35, 2.78, 8.1, 0, .04, 'SIDING', (.36, .26, .19), 2) if m.lod < 2 else f.quad(.35, 2.35, 2.78, 8.1, .03, 'SIDING', (.36, .26, .19), 2); f.win(1.35, 3.7, 1.2, 1.2, 'n', rec=-.045); f.win(1.35, 6.3, .5, 1.1, 'n', rec=-.045); m.w = 3; shed(m, x0 - .2, x1 + .2, z0 - .25, z1 + .55, 10.0, 8.35, (.15, .15, .16)); m.w = 1
    for s, x in ((1, x1), (-1, x0)): p = [(x, 8.28, z1), (x, 8.28, z0), (x, 9.9, z0)]; m.w = 5; m.poly(p[::s], 'SIDING', WHITE, 0, [(-q[2], q[1]) for q in p[::s]]); m.w = 1
    F(m, 'b', z0).quad(x0, x1, 8.28, 9.88, 0, 'SIDING', WHITE, 0, 2); f.balcony(-2.45, -.1, 3.02, 1.0, 'panel', (.36, .26, .19), 2, wash=.7); m.bx(-.2, .2, 2.67, 2.71, -2.7, -2.3, 'EMISSIVE', WARM, 50); m.lights.append((0, 2.5, -2.5, 12, 7.5, 3.6, 8, .3)); bike(m, 1.75, -4.4, .3, (.62, .62, .60), .05); pots(m, -2.2, -.6, -4.9, 2, .05, 4); mailbox(m, x1 - .17, z1 + .06, 1.25, DARK); F(m, 'r', x1, z1).kit('pipe@.3 vent@4.4,5.4 meter@5.6 ac@8.4 vent@7.3,2.4 acw@5,5.4', 8.2); F(m, 'l', x0, z1).kit('pipe@10 vent@6.6,5.4 ac@7.4 heater@9 vent@3.6,8', 8.2); f.bracket(-2.4, 7.9); antenna(m, -1.6, 9.6, -8, 1.5)
put('sbnarrow3', narrow3, 'suburb', 2.75, 5.25, 'small', boxes=[(0, -7.8, 2.7, 2.65, -2.5, 9.6), (0, -2.6, 2.7, 2.6, 2.7, 9), (2.5, -.8, .2, .8, -2.5, 2.7), (-2.55, -.15, .15, .15, -2.5, 2.7)])

def lgarden(m): # L-shaped house around a garden behind a block wall
    lot(m, -6.2, 6.2, -12.2, 0, .08, 'grass'); a = (-5.9, .4, -11.8, -5.3); b = (.4, 5.6, -11.8, -1.6); base(m, *a); base(m, *b)
    body(m, *a, .42, 3.25, 'SIDING', WHITE, 3, fr=BRONZE, f=[(-4.1, .5, 2.6, 2.0, 's'), (-1.3, .5, 2.6, 2.0, 's')], b=[(-3.5, 1.2, 1.2, 1), (-1, 1.3, .7, .7, 'g')], l=[(2, 1.2, 1.2, 1.1, 's'), (5, 1.4, .6, .6, 'g')], sides='fbl'); body(m, *b, .42, 5.6, 'SIDING', WHITE, 3, fr=BRONZE, f=[(3.9, .45, 1.7, 2.05, 'T'), (3.0, 3.7, 1.8, 1.3, 'sr')], b=[(3, 1.2, 1.2, 1), (3, 3.9, 1.2, 1.1)], l=[(1.9, .9, 1.2, 1.4, 's'), (2.0, 3.8, 1.2, 1.2, 's'), (6.6, 4.5, .7, .7)], r=[(2.4, 1.2, 1.2, 1.1, 'g'), (6.2, 1.4, .7, .7, 'g'), (9, 1.2, 1.2, 1, 's'), (2, 3.9, 1.2, 1.1, 'h'), (7.6, 3.9, 1.2, 1.1, 'h')])
    roof(m, *b, 5.6, 1.75, .6, 'tile', BROWNTILE, 'iri', 'z', infill=('SIDING', WHITE, 3)); roof(m, a[0], a[1] + 1.2, a[2], a[3], 3.25, 1.75, .75, 'tile', BROWNTILE, 'gable', infill=('SIDING', WHITE, 3)); shed(m, 2.7, 5.9, -1.65, -.35, 3.1, 2.65, BROWNTILE, 'tile'); [m.bx(x - .06, x + .06, 0, 2.62, -.56, -.44, 'WOOD', TIMBER) for x in (2.9, 5.7)]
    m.bx(-5.6, .1, .34, .42, -5.3, -4.4, 'WOOD', (.44, .31, .20)); [m.bx(x - .05, x + .05, 0, .34, -4.55, -4.45, 'WOOD', TIMBER) for x in (-5.4, -3.6, -1.8, -.1)] # veranda
    blockwall(m, -6.2, 1.5, -.12, 1.25); hedge(m, -6.1, 1.4, -.85, -.35, .1, 1.75, n=330 if not m.lod else 0); blockwall(m, -12.1, -.2, -6.1, 1.25, .06, False, face='x'); [m.bx(x - .17, x + .17, -2.5, 1.75, -.34, 0, 'SIDING', (.70, .66, .58), 6) for x in (1.75, 5.95)]; mailbox(m, 1.75, .04, 1.3, (.30, .16, .08)); F(m, 'f', -1.6).lamp(5.15, 2.05); m.bx(1.66, 1.84, 1.75, 1.95, -.26, -.08, 'EMISSIVE', WARM, 60)
    niwaki(m, -2.6, -2.4, 2.7, .08); tree(m, -5.0, -3.2, 3.6, 1.25, .08, (.46, .56, .28), 230, 5); leaves(m, (-.9, .35, -1.6), (.55, .42, .5), 40, .14); [m.cyl((x, .05, z), (x, .13, z), .24, .22, 7, 'ROCK') for x, z in ((3.6, -1.0), (2.2, -2.2), (1.2, -3.0), (.2, -3.7), (-.6, -4.1))]; m.cyl((-3.9, .05, -4.0), (-3.9, .55, -4.0), .22, .26, 8, 'ROCK')
    F(m, 'r', 5.6, -1.6).kit('pipe@.3 meter@1 ac@4.4 gas@7.7 vent@5.4,2.6 heater@7 vent@4,5', 5.5); F(m, 'l', -5.9, -5.3).kit('ac@3.4 lpg@5.9 pipe@.3,3.1', 3.1); F(m, 'l', .4, -1.6).kit('dish@.5,4.5 pipe@.25'); F(m, 'f', -1.6).bracket(.8, 5.1); antenna(m, 3, 7, -8); F(m, 'f', -5.3).washing(-5.4, -2.4, 2.35, 1.3, .8)
put('sblgarden', lgarden, 'suburb', 6.2, 6.1, 'garden,corner', boxes=[(3, -6.7, 2.6, 5.1, -2.5, 6.5), (-2.75, -8.55, 3.15, 3.25, -2.5, 4.5), (-2.35, -.35, 3.85, .4, -2.5, 1.7), (5.95, -.17, .17, .17, -2.5, 1.75)])

def twofamily(m): # one family per floor; the upper one has its own steel stair outside
    x0, x1, z0, z1 = -4.3, 5.6, -9.0, -.9; base(m, x0, x1, z0, z1); c = (.92, .90, .86); body(m, x0, x1, z0, z1, .42, 6.0, 'SIDING', c, 0, fr=ALU, f=[(3.9, .45, .9, 2.05, 'Dw'), (-2.4, .55, 2.6, 1.9, 's'), (1.3, .95, 1.7, 1.4, 's'), (-2.4, 3.55, 2.6, 1.9, 's'), (1.3, 3.55, 1.7, 1.9, 's'), (4.2, 4.2, .7, .9, 'g')], b=[(-2, 1.2, 1.2, 1, 's'), (2, 1.2, 1.7, 1.1, 's'), (4.5, 1.5, .6, .6), (-2, 4.1, 1.2, 1), (2, 4.1, 1.7, 1.1)], l=[(5.6, .9, 1.2, 1.2, 's'), (.9, 3.45, .9, 2.05, 'Dw'), (4, 4.2, .7, .7, 'g'), (6.7, 4, 1.2, 1.1, 'h')], r=[(1.8, 1.4, .7, .7, 'g'), (5, 1.2, 1.2, 1, 's'), (2, 4.2, .7, .8, 'g'), (6, 4, 1.2, 1.1, 'h')])
    roof(m, x0, x1, z0, z1, 6.0, 1.15, .45, 'metal', (.22, .27, .32), 'gable', infill=('SIDING', c, 0)); F(m, 'f', z1).balcony(-4.0, 2.6, 3.4, 1.15, 'panel', c, 0, wash=.9, post=True); F(m, 'f', z1).futon(-1.0, 4.45, 1.15, 1.2, (.78, .72, .80))
    g = (.30, .36, .34); q = H(m.lod); stair(q, 0, 4.7, -.45, .45, .05, 3.4, g); m.add(q, (-4.85, 0, -6.7), -pi / 2); m.bx(-5.35, x0, 3.28, 3.40, z1 - 1.75, z1 - .05, 'METAL', g); F(m, 'l', -5.35).bars(z1 - 1.75, z1 - .05, 3.5, 4.45, -.02, g, .14); F(m, 'f', z1 - .05).bars(-5.35, x0, 3.5, 4.45, -.02, g, .14); [m.bx(-5.33, -5.25, 0, 3.28, z - .04, z + .04, 'METAL', g) for z in (z1 - .1, z1 - 1.7)]; F(m, 'l', x0, z1).canopy(z1 - 1.6, z1 - .2, 5.75, 1.0, .06, g)
    f = F(m, 'f', z1); f.canopy(3.1, 5.3, 2.75, 1.05, .10, (.4, .42, .44)); f.lamp(4.7, 2.1); F(m, 'l', x0, z1).lamp(z1 - 1.75, 5.3, real=(9, 6, 3), rad=7); step(m, 3.1, 4.8, .3, (.16, .34), z1); [mailbox(m, 5.25, z1 + .12, y, (.7, .7, .68)) for y in (1.2, 1.5)]; bike(m, 2.4, -.3, 1.5, (.12, .26, .2)); bike(m, 1.6, -.4, 1.7, (.5, .5, .5)); pots(m, 4.9, 5.7, -.4, 2); F(m, 'r', x1, z1).kit('pipe@.3 meter@1 gas@3.2 ac@3.9 acw@4,3.7 vent@1.2,2.6 vent@1.2,5.4 heater@7.2', 5.9); F(m, 'l', x0, z1).kit('ac@7.2 pipe@7.9 lpg@3.4', 5.9); f.bracket(5.3, 5.7); antenna(m, 3, 7, -5)
put('sbtwofamily', twofamily, 'suburb', 5.6, 4.6, 'small')

def showa(m): # dark timber house of the 1950s with a rusty corrugated annex
    x0, x1, z0, z1 = -5.0, 1.6, -8.0, -.5; base(m, x0, x1, z0, z1, .35); wd = (.33, .25, .19); body(m, x0, x1, z0, z1, .35, 2.9, 'SIDING', wd, 2, fr=OLDWOOD, f=[(-3.7, .4, 1.7, 2.0, 'T'), (-.6, .75, 2.4, 1.5, 'gs')], b=[(-3, 1.1, 1.2, 1, 'g'), (0, 1.1, 1.2, 1)], l=[(2, 1.1, 1.7, 1.1, 'b'), (5.4, 1.4, .7, .6, 'g')], r=[(5.6, 1.1, 1.2, 1)]); body(m, x0 + .4, x1 - .4, z0 + .5, z1 - .9, 2.9, 5.3, 'SIDING', wd, 2, fr=OLDWOOD, f=[(-1.7, 3.75, 3.2, 1.15, 'r')], b=[(-1.7, 3.8, 1.7, 1.1)], l=[(2.5, 3.8, 1.2, 1.1, 'r')], r=[(2.5, 3.8, 1.2, 1.1, 'b')]); [F(m, 'f', z1 - .9).box(x0 + .4, x1 - .4, 4.98, 5.3, 0, .02, 'SIDING', (.75, .70, .60), 6) for _ in (0,) if m.lod < 2]
    roof(m, x0 + .4, x1 - .4, z0 + .5, z1 - .9, 5.3, 1.7, .7, 'tile', (.20, .20, .20), 'gable', infill=('SIDING', wd, 2)); shed(m, x0 - .5, x1 + .3, z1 - .92, z1 + .85, 3.45, 2.62, (.20, .20, .20), 'tile')
    for c, p, q0, q1 in (('l', x0 + .4, z0 + .3, z1 - .9), ('r', x1 - .4, -(z1 - .9), -(z0 + .3))): s = F(m, c, p); m.w = 3; m.poly([s.P(q0, 2.72, .85), s.P(q1, 2.72, .85), s.P(q1, 3.1, -.0), s.P(q0, 3.1, -.0)], 'KAWARA', (.2, .2, .2), 1, [(q0, 0), (q1, 0), (q1, .95), (q0, .95)]); m.w = 1
    rust = (.55, .36, .26); body(m, x1 + .0, 5.0, -7.4, -1.6, -.2, 2.5, 'RUST', rust, 1, fr=ALU, f=[(3.4, -.1, 1.9, 2.2, 'O')], b=[(3, 1, 1, .8)], r=[(2.5, 1.1, 1.2, .8, 'g')], sides='fbr'); shed(m, x1 - .1, 5.35, -7.6, -1.1, 3.15, 2.48, (.46, .33, .26), 'rust'); F(m, 'f', -1.6).box(3.9, 4.4, -.1, 2.1, .02, .07, 'SIDING', (.45, .50, .50), 4); m.bx(x1, 5, -2.5, -.2, -7.4, -1.6, 'CONCRETE', CON); F(m, 'f', -1.6).quad(x1, 5.0, 2.45, 2.62, -.0, 'RUST', rust, 1)
    crates(m, 4.75, -1.2, 4); crates(m, 2.2, -1.2, 2, (.55, .10, .08)); m.cyl((1.95, 0, -.8), (1.95, .82, -.8), .29, .29, 12, 'METAL', (.12, .28, .42)); m.cyl((1.95, .82, -.8), (1.95, .85, -.8), .31, .31, 12, 'METAL', (.55, .56, .55)); [m.bx(5.02, 5.2, .02 + k * .13, .13 + k * .13, -5.6, -3.4, 'WOOD', (.44 - .03 * k, .33, .24)) for k in range(4)]; pots(m, -2.4, 1.5, -.12, 9, 0, 21); pots(m, -4.95, -4.65, -.1, 1, 0, 2); bike(m, 3.2, -.75, 1.35, (.10, .12, .12)); f = F(m, 'f', z1); f.lamp(-2.55, 2.15); f.box(-2.7, -2.4, 1.2, 1.7, 0, .05, 'WOOD', (.55, .42, .28)); mailbox(m, -2.55, z1 + .12, 1.0); step(m, -4.6, -2.8, .1, (.22,), z1); F(m, 'l', x0, z1).kit('meter@.7 ac@4 lpg@6.6 pipe@.25,2.6 vent@6,2.3', 2.8); f.bracket(1.1, 2.4); F(m, 'f', z1 - .9).bracket(.9, 4.8); antenna(m, -3, 6.6, -4.6, 2.4); F(m, 'f', z1 - .9).washing(-4.2, .8, 4.95, .55, .7)
put('sbshowa', showa, 'suburb', 5.2, 4.1, 'small', boxes=[(-1.7, -4.25, 3.3, 3.75, -2.5, 6), (3.3, -4.5, 1.7, 2.9, -2.5, 3)])

def tobacco(m): # corner shop: glass on two sides, counter window, red sign, drinks machine
    x0, x1, z0, z1 = -3.6, 3.6, -7.6, -.5; base(m, x0, x1, z0, z1, .2); body(m, x0, x1, z0, z1, .2, 3.0, 'SIDING', (.72, .70, .64), 5, fr=ALU, f=[(-1.9, .75, 2.4, 1.5, 'S'), (.35, .2, 1.6, 2.1, 'S')], r=[(1.7, .75, 2.6, 1.5, 'S'), (5.5, .25, .9, 2.0, 'D')], l=[(4, 1.3, 1.2, .9, 'g')], b=[(0, 1.2, 1.2, 1)]); body(m, x0, x1, z0, z1, 3.0, 5.75, 'SIDING', WHITE, 1, fr=ALU, f=[(-1.8, 3.8, 1.7, 1.2, 'sr'), (1.7, 3.8, 1.7, 1.2, 'sr')], r=[(1.7, 3.8, 1.7, 1.2, 'sr'), (5.4, 4, .7, .9, 'h')], l=[(2, 3.9, 1.2, 1.1, 'h'), (5.4, 3.9, 1.2, 1.1, 'h')], b=[(-1.5, 3.9, 1.2, 1.1), (1.5, 3.9, 1.2, 1.1)])
    roof(m, x0, x1, z0, z1, 5.75, 1.5, .5, 'tile', BLUETILE, 'hip'); f = F(m, 'f', z1); r = F(m, 'r', x1, z1); f.awning(x0, x1 + .02, 3.05, 1.0, .35, (.62, .10, .08), (.86, .84, .80)); r.awning(-z1 - .02, 3.7, 3.05, .9, .35, (.62, .10, .08), (.86, .84, .80)); f.box(-3.0, .3, 3.1, 3.72, .02, .14, 'METAL', (.72, .05, .04), 26, ''); write(f, 'たばこ', -1.35, 3.18, .46, .16, (1, 1, 1), 'METAL', 60)
    f.box(-3.1, -.7, .62, .73, 0, .28, 'WOOD', (.5, .36, .24)); vend(m, 2.55, z1 + .45, 1); vend(m, 1.5, z1 + .45, 0); f.lamp(.35, 2.55, COOL, real=(13, 13, 14), rad=11); r.box(-z1 + 3.05, -z1 + 3.6, 3.2, 5.2, .02, .12, 'METAL', (.72, .05, .04), 26, ''); write(r, 'たばこ', -z1 + 3.32, 4.65, .44, .14, WHITE, 'METAL', 60, tall=True); pots(m, -3.5, -.9, -.12, 6, 0, 31); crates(m, 3.95, -4.1, 3, (.60, .52, .05)); m.box((.95, .48, .05), (.22, .46, .02), 'METAL', (.85, .84, .80), 0, .15); m.box((-3.35, .55, -.05), (.16, .55, .16), 'METAL', (.72, .05, .04)); m.box((-3.35, 1.13, -.05), (.18, .04, .18), 'METAL', (.72, .05, .04))
    F(m, 'l', x0, z1).kit('ac@2.4 meter@.7 pipe@.25 gas@5.6 vent@5,2.6 vent@3.7,5.2', 5.6); r.kit('acw@3.7,3.2 pipe@6.8 heater@6.6'); f.bracket(3.2, 5.35); antenna(m, -1, 7, -4); r.lamp(5.0, 2.3, real=None)
put('sbtobacco', tobacco, 'suburb', 3.7, 4.0, 'corner,shop,small')

def apato(m): # wooden apartment house: four rooms per floor, gallery and stair of painted steel in front
    x0, x1, z0, z1 = -6.7, 6.7, -8.4, -1.6; c = (.88, .86, .80); W = 13.4 / 4; base(m, x0, x1, z0, z1, .25); D = [x0 + W * (k + .28) for k in range(4)]; N = [x0 + W * (k + .72) for k in range(4)]
    body(m, x0, x1, z0, z1, .25, 5.9, 'SIDING', c, 0, fr=ALU, f=[(a, .27, .8, 2.0, 'D') for a in D] + [(a, 1.2, 1.1, .9, 'g') for a in N] + [(a, 3.12, .8, 2.0, 'D') for a in D] + [(a, 4.05, 1.1, .9, 'g') for a in N], b=[(x0 + W * (k + .5), y, 1.8, 1.8, 's') for k in range(4) for y in (.45, 3.3)], l=[(3.4, 1.3, .7, .9, 'h'), (3.4, 4.2, .7, .9, 'h')], r=[(3.4, 1.3, .7, .9, 'h'), (3.4, 4.2, .7, .9, 'h')])
    roof(m, x0, x1, z0, z1, 5.9, 1.2, .45, 'metal', (.36, .14, .10), 'gable', infill=('SIDING', c, 0), og=.3); g = (.36, .42, .40); f = F(m, 'f', z1); m.bx(x0, x1 + .0, 2.92, 3.06, z1, z1 + 1.2, 'METAL', g); f.bars(x0, x1 - 1.0, 3.16, 4.1, 1.17, g, .13); F(m, 'l', x0).bars(z1, z1 + 1.17, 3.16, 4.1, -.02, g, .13); [m.bx(x - .045, x + .045, -.3, 5.6, z1 + 1.12, z1 + 1.2, 'METAL', g) for x in (x0 + .05, x0 + W, x0 + 2 * W, x0 + 3 * W, x1 - .05)]
    m.w = 2; m.poly([(x0 - .3, 5.55, z1 + 1.45), (x1 + .3, 5.55, z1 + 1.45), (x1 + .3, 5.95, z1 - .02), (x0 - .3, 5.95, z1 - .02)], 'METAL', (.36, .14, .10)); m.w = 1; m.bx(x0 - .3, x1 + .3, 5.47, 5.55, z1 + 1.42, z1 + 1.45, 'METAL', g)
    q = H(m.lod); stair(q, 1.9, x1 - 1.0, z1 + 1.25, z1 + 2.1, .05, 3.05, g); m.add(q); m.bx(x1 - 1.0, x1, 2.95, 3.06, z1 + 1.2, z1 + 2.12, 'METAL', g); f.bars(x1 - 1.0, x1, 3.16, 4.1, 2.1, g, .13); F(m, 'r', x1).bars(-z1 - 2.1, -z1, 3.16, 4.1, -.02, g, .13); [m.bx(x - .04, x + .04, -.3, 2.95, z1 + 2.02, z1 + 2.1, 'METAL', g) for x in (x1 - .95, x1 - .05)]
    for k, (a, y) in enumerate([(e, y) for y in (.25, 3.06) for e in D]): f.lamp(a + .62, y + 1.95, COOL if k % 3 else WARM, .05, None, par=50); f.box(a - .72, a - .58, y + .5, y + 1.0, 0, .12, 'METAL', (.62, .62, .58)); f.meter(a - .85, y + 1.7, y + 2.5) if y > 1 else f.gas(a + 1.02 if k != 3 else a - .95); k in (1, 2, 5, 7) and f.box(a + 1.6, a + 1.95, y, y + .5, .05, .35, 'METAL', [(.7, .7, .68), (.15, .3, .5), (.75, .72, .65)][k % 3])
    m.bx(-2.3, -1.2, .9, 1.7, -.42, -.12, 'METAL', (.66, .66, .64)); [m.bx(-2.25 + .27 * (k % 4), -2.02 + .27 * (k % 4), .95 + .36 * (k // 4), 1.27 + .36 * (k // 4), -.12, -.10, 'METAL', (.45, .46, .46)) for k in range(8)]; [m.bx(x - .03, x + .03, -.2, .9, -.3, -.24, 'METAL', DARK) for x in (-2.2, -1.3)]; [bike(m, x, -.75, 1.5 + .1 * (k % 2), [(.45, .05, .05), (.6, .6, .6), (.12, .2, .4), (.1, .1, .1)][k]) for k, x in enumerate((-6.0, -5.4, -4.7, -.4))]
    b = F(m, 'b', z0); [b.balcony(-(x0 + W * (k + .5)) - 1.35, -(x0 + W * (k + .5)) + 1.35, 3.15, .95, 'bars', g, wash=.7 * (k % 2), side='lr') for k in range(4)]; [b.ac(-(x0 + W * (k + .5)) + 1.6, 0) for k in range(4)]; F(m, 'l', x0, z1).kit('pipe@.4 pipe@6.4 meter@1.6 vent@2.6,2.6 vent@2.6,5.3 heater@5.2', 5.8); F(m, 'r', x1, z1).kit('pipe@.4 pipe@6.4 vent@2.6,2.6 vent@2.6,5.3 lpg@5 acw@1.6,4', 5.8); f.bracket(-6.5, 5.3); m.lights += [(-3.3, 2.6, -.8, 12, 12, 11, 9, .3), (3.4, 5.2, -.7, 12, 10, 7, 9, .3)]; pots(m, -.1, 1.4, -.7, 3); antenna(m, -4, 6.9, -5)
put('sbapato', apato, 'suburb', 6.8, 4.7, 'flat')

def mansion(m): # four storeys of small flats: tiled frame, deep balconies, stair tower with a slit of glass
    x0, x1, z0, z1 = -7.4, 7.4, -11.4, -1.3; c = (.86, .80, .72); H4 = 12.2; m.bx(x0 - .02, x1 + .02, -2.5, .3, z0 - .02, z1, 'CONCRETE', CON, 0, 'd') if m.lod < 2 else None; fl = [.3 + 2.95 * k for k in range(4)]; tw = -4.6
    sd = lambda e: [(t, y + 1.1, 1.1, 1.1, 'h') for y in fl for t in ((2.6, 7.4) if e else (3.6, 8))]
    body(m, x0, x1, z0, z1, .3, H4, 'SIDING', c, 5, fr=ALU, f=[(a, y + .1, 1.7 + .1 * (a > 0), 2.0) for y in fl[1:] for a in (-2.9, .15, 3.1, 5.95)] + [(a, .4, 1.8, 2.0, 's') for a in (.15, 3.1, 5.95)], b=[(a, y + 1.1, .7, .9, 'g') for y in fl for a in (-5, -1.6, 1.8, 5.2)], l=sd(0), r=sd(1))
    flat(m, x0, x1, z0, z1, H4, .5, .15, 'SIDING', c, 5); f = F(m, 'f', z1); [f.balcony(-4.4, x1, y, 1.25, 'panel', (.80, .78, .73) if k else (.80, .78, .73), 6, hi=1.05, wash=.0) for k, y in enumerate(fl[1:])]; [m.bx(x - .06, x + .06, .3 if x > 0 else 3.2, H4, z1, z1 + 1.15, 'SIDING', c, 5, 'bdu') for x in (-1.4, 1.63, 4.53)]; f.canopy(-4.4, x1, H4 - .12, 1.25, .12, (.72, .70, .66), 'CONCRETE')
    [f.washing(a - 1.2, a + 1.1, y + 1.95, .75, .8) for a, y in ((3.0, fl[1]), (6.0, fl[2]), (-3.0, fl[3]), (.1, fl[2]))]; f.futon(.4, fl[3] + 1.1, 1.25, 1.1, (.55, .62, .75)); f.futon(5.7, fl[1] + 1.1, 1.25, 1.0, (.80, .70, .66)); [f.ac(a, y, False) if m.lod == 0 and k % 2 else None for k, (a, y) in enumerate((a, y) for y in fl[1:] for a in (-1.75, 1.2, 4.15))]
    m.bx(x0 - .0, tw, -2.5, H4 + 1.6, z1 - .02, z1 + 1.25, 'SIDING', (.55, .42, .34), 5, 'd'); t = F(m, 'f', z1 + 1.25); [t.win(-6.0, y + .75, .8, 1.6, 'n', rec=-.02) for y in (2.75, 5.7, 8.65)]; t.canopy(x0 + .1, tw + .2, 2.75, 1.0, .16, DARK); t.win(-6.0, .32, 1.6, 2.2, 'P', rec=-.02); write(t, 'HEIM K-2', -6.0, 3.02, .24, .03, (.75, .72, .65)); m.lights += [(-6, 2.5, .6, 14, 11, 7, 11, .3), (3, 2.4, .3, 8, 7, 5, 9, .3)]; m.bx(-6.2, -5.8, 2.70, 2.74, .2, .5, 'EMISSIVE', WARM, 60)
    m.bx(x0 + .9, tw - .9, H4 + 1.55, H4 + 3.2, z1 - 4.2, z1 - 1.5, 'METAL', (.62, .64, .62)); m.bx(x0, tw, H4, H4 + 1.6, z1 - 2.6, z1 - .02, 'SIDING', (.55, .42, .34), 5, 'd'); m.bx(x0 - .05, tw + .05, H4 + 1.6, H4 + 1.7, z1 - 2.65, z1 + 1.3, 'CONCRETE', CON); m.cyl((4, H4, -8), (4, H4 + 1.7, -8), .75, .75, 14, 'METAL', (.70, .68, .60)); [m.bx(x - .3, x + .3, H4 + .1, H4 + .75, -9, -8.6, 'METAL', (.75, .75, .72)) for x in (-2, -1, 0, 1)]
    hedge(m, -.9, 7.2, -.30, .15, 0, .95, n=170 if not m.lod else 0); m.bx(-1.0, 7.3, -2.5, .28, -.38, .22, 'CONCRETE', CON, 0, 'd'); [bike(m, x, .1, 1.45, q) for x, q in ((-4.1, (.5, .5, .5)), (-3.4, (.4, .06, .05)))]; F(m, 'r', x1, z1).kit('pipe@.4 pipe@9.6 meter@1.2 gas@5 vent@4.6,2.6 vent@4.6,5.5 vent@4.6,8.4 vent@4.6,11.3 ac@6', 12); F(m, 'l', x0, z1).kit('pipe@9.6 ac@5.6 vent@5.6,2.6 vent@5.6,5.5 vent@5.6,8.4 heater@6.6', 12); f.bracket(7.2, 10.6); antenna(m, 1.5, 12.6, -5, 2.6)
put('sbmansion', mansion, 'suburb', 7.45, 5.8, 'flat', 'mid')

def dentist(m): # clinic downstairs, family upstairs; white tiles, green cross and a sign on a pole
    x0, x1, z0, z1 = -5.2, 5.2, -9.4, -2.2; lot(m, -5.4, 5.4, -9.6, 0, .05, 'concrete'); base(m, x0, x1, z0, z1, .3); w = (.88, .88, .86); body(m, x0, x1, z0, z1, .3, 3.3, 'SIDING', w, 5, fr=ALU, f=[(-2.9, .35, 2.4, 2.5, 'S'), (.1, .9, 1.8, 1.5), (3.0, .9, 2.4, 1.5)], l=[(2.4, 1.3, 1.2, 1, 'g'), (5.6, 1.4, .7, .7)], r=[(1.6, .9, .7, 1.5), (4.2, .4, .9, 2.0, 'D')], b=[(-3, 1.4, 1.2, .9, 'g'), (1, 1.4, 1.2, .9, 'g')]); body(m, x0 + 1.6, x1, z0, z1 - .0, 3.3, 6.2, 'SIDING', WHITE, 1, fr=ALU, f=[(-1.6, 3.7, 1.8, 1.9, 's'), (1.4, 4.2, 1.2, 1.1, 'h'), (3.8, 4.2, 1.2, 1.1, 'h')], b=[(0, 4.2, 1.7, 1.1), (3.6, 4.2, 1.2, 1.1)], l=[(3, 4.2, 1.2, 1.1, 'h')], r=[(2, 4.2, 1.2, 1.1, 'h'), (5.4, 4.3, .7, .8)])
    flat(m, x0, x0 + 1.62, z0, z1, 3.3, .3, .1, 'SIDING', w, 5); roof(m, x0 + 1.6, x1, z0, z1, 6.2, 1.6, .5, 'slate', (.12, .17, .24), 'hip'); f = F(m, 'f', z1); f.box(x0 + .1, x1 - .1, 2.95, 3.6, .02, .14, 'METAL', (.10, .42, .40), 10, ''); write(f, 'DENTAL CLINIC', 2.65, 3.09, .34, .165, WHITE, 'METAL', 60); f.balcony(-3.3, .2, 3.72, .9, 'panel', WHITE, 1, wash=.4)
    m.bx(4.62, 4.74, -.3, 4.9, -.40, -.28, 'METAL', (.75, .75, .74)); s = F(m, 'f', -.26); s.sign(0, 13, 4.68, 2.2, .72, 32, .02, (.8, .8, .8)); F(m, 'b', -.42).sign(0, 13, -4.68, 2.2, .72, 32, .02, (.8, .8, .8)); f.canopy(-4.4, -1.4, 2.72, 1.25, .12, (.85, .85, .84)); step(m, -4.2, -1.6, .8, (.16, .30), z1); m.poly([(-1.5, .04, z1 + 1.5), (-.6, .04, z1 + 1.5), (-.6, .31, z1), (-1.5, .31, z1)], 'CONCRETE', CON); [m.tube([V(x, .1, z1 + 1.4), V(x, 1.0, z1 + 1.4), V(x, 1.15, z1 + .1)], .02, 5, 'GALV') for x in (-1.55, -.55)]
    m.lights += [(-2.9, 2.5, z1 + .8, 13, 14, 15, 11, .4), (4.68, 3.4, .6, 5, 8, 8, 9, .5)]; m.bx(-3.3, -2.5, 2.68, 2.71, z1 + .4, z1 + .6, 'EMISSIVE', COOL, 60); hedge(m, .2, 4.2, z1 + .15, z1 + .55, .05, .7, n=110 if not m.lod else 0); [m.bx(x - .05, x + .05, .051, .066, -2.0, -.1, 'METAL', (.75, .75, .72), 0, 'd') for x in (-5.2, -2.6, 0, 2.6)]; [m.box((x, .11, -1.75), (.35, .06, .08), 'CONCRETE', (.6, .6, .58)) for x in (-3.9, -1.3, 1.3)]
    F(m, 'r', x1, z1).kit('pipe@.3 ac@2.6 ac@5.6 meter@6.4 lpg@6.3 vent@3.3,2.7 lamp@3.4,2.2 vent@4,5.4', 6); F(m, 'l', x0, z1).kit('ac@3.8 ac@4.8 gas@6.6 pipe@7,3.2 vent@6.4,2.7', 3.2); f.bracket(4.9, 5.8); antenna(m, 2, 7.2, -6)
put('sbdentist', dentist, 'suburb', 5.4, 4.8, 'shop,small', boxes=[(0, -5.8, 5.2, 3.6, -2.5, 7), (4.68, -.34, .15, .15, 0, 5)])

def hair(m): # hairdresser under a rounded pink front, living upstairs
    x0, x1, z0, z1 = -3.4, 3.4, -9.6, -.6; base(m, x0, x1, z0, z1, .2); p = (.80, .52, .50); body(m, x0, x1, z0, z1, .2, 3.4, 'SIDING', p, 6, fr=(.85, .85, .83), f=[(-1.35, .55, 3.0, 2.0, 'S'), (1.7, .22, 1.2, 2.2, 'S')], l=[(3, 1.3, 1.2, 1), (6.6, 1.4, .7, .7, 'g')], r=[(4.6, .3, .9, 2.0, 'D'), (7.2, 1.4, .7, .7, 'g')], b=[(0, 1.2, 1.2, 1)]); body(m, x0, x1, z0, z1, 3.4, 6.35, 'SIDING', WHITE, 1, fr=ALU, f=[(-1.5, 3.95, 2.4, 1.7, 'b'), (1.6, 4.3, 1.2, 1.2, 'r')], l=[(2, 4.3, 1.2, 1.1, 'h'), (6, 4.3, 1.2, 1.1, 'h')], r=[(2.4, 4.3, .7, 1.1, 'h'), (6.4, 4.3, 1.2, 1.1, 'h')], b=[(-1.4, 4.2, 1.2, 1.1), (1.4, 4.2, 1.2, 1.1)])
    m.w = 3; [m.poly(q, 'SIDING', WHITE, 1, [(abs(v[2]), v[1]) if s else (v[0], v[1]) for v in q]) for s, q in ((0, [(x0, 6.33, z1), (x1, 6.33, z1), (x1, 7.5, z1), (x0, 6.9, z1)]), (1, [(x1, 6.33, z1), (x1, 6.33, z0), (x1, 6.8, z0), (x1, 7.5, z1)]), (1, [(x0, 6.33, z0), (x0, 6.33, z1), (x0, 6.9, z1), (x0, 6.4, z0)]), (0, [(x1, 6.33, z0), (x0, 6.33, z0), (x0, 6.4, z0), (x1, 6.8, z0)]))]; m.poly([(x0 - .2, 6.92, z1 + .3), (x1 + .2, 7.55, z1 + .3), (x1 + .2, 6.80, z0 - .2), (x0 - .2, 6.40, z0 - .2)], 'METAL', (.30, .32, .34)); m.w = 1; m.lod < 2 and m.poly([(x0 - .2, 6.80, z1 + .3), (x1 + .2, 7.43, z1 + .3), (x1 + .2, 7.55, z1 + .3), (x0 - .2, 6.92, z1 + .3)], 'METAL', (.80, .80, .78))
    f = F(m, 'f', z1); n = 7
    for k in range(n): # half-round awning
        a, b = pi / 2 * k / n, pi / 2 * (k + 1) / n; m.poly([f.P(-3.3, 2.65 + .75 * math.cos(b), .95 * math.sin(b)), f.P(3.3, 2.65 + .75 * math.cos(b), .95 * math.sin(b)), f.P(3.3, 2.65 + .75 * math.cos(a), .95 * math.sin(a)), f.P(-3.3, 2.65 + .75 * math.cos(a), .95 * math.sin(a))], 'METAL', (.62, .16, .24))
    [m.poly([f.P(a, 2.65, 0)] + [f.P(a, 2.65 + .75 * math.cos(pi / 2 * k / n), .95 * math.sin(pi / 2 * k / n)) for k in range(n + 1)], 'METAL', (.62, .16, .24)) for a in (-3.3, 3.3)]; write(f, 'HAIR SALON', -.2, 2.72, .34, .985, WHITE, 'METAL', 50); f.flag(14, 3.0, 3.7, .5)
    for k in range(9): # barber's pole
        c = [(1, .06, .05), (1, 1, 1), (.08, .2, 1)][k % 3]; m.cyl((3.05, 1.05 + k * .11, z1 + .22), (3.05, 1.16 + k * .11, z1 + .22), .095, .095, 10, 'EMISSIVE', c, 26, False)
    [m.cyl((3.05, y, z1 + .22), (3.05, y + .1, z1 + .22), .12, .12, 10, 'GALV') for y in (.95, 2.04)]; f.box(3.0, 3.1, 1.0, 1.05, 0, .2, 'GALV'); m.lights += [(-.5, 2.3, .7, 15, 12, 10, 11, .4), (3.1, 4.6, 0, 7, 4, 6, 8, .4)]; pots(m, -3.2, .4, -.15, 6, 0, 41); m.box((.75, .5, .15), (.25, .48, .02), 'METAL', (.12, .10, .10), 0, -.2); bike(m, 2.4, .15, 1.6, (.70, .45, .50))
    F(m, 'r', x1, z1).kit('pipe@.3 ac@2.3 meter@3.5 heater@8 vent@5.6,2.7 vent@4.4,5.5 lamp@5.3,2.1', 6.3); F(m, 'l', x0, z1).kit('ac@1.5 ac@4.8 gas@7.6 pipe@8.7 vent@5.6,2.7 vent@4,5.6', 6.2); f.bracket(-3.1, 6.1); f.dish(-2.9, 5.9)
put('sbhair', hair, 'suburb', 3.45, 4.85, 'shop,small')

def cleaning(m): # dry cleaner: low shop with a tall blue false front, steam pipes and work room behind
    x0, x1, z0, z1 = -4.4, 4.4, -10.6, -.8; bl = (.10, .30, .58); base(m, x0, x1, z0, z1, .18); body(m, x0, x1, z0, z1, .18, 3.5, 'SIDING', (.86, .87, .88), 0, fr=ALU, f=[(-2.0, .2, 4.2, 2.4, 'S'), (2.0, .2, 2.7, 2.4, 'S')], l=[(3, 1.4, 1.7, .9, 'g'), (6.6, 1.4, 1.7, .9, 'g')], r=[(2.5, 1.4, 1.7, .9, 'g'), (6, .3, .9, 2.0, 'D'), (8.4, 1.6, .9, .6, 'g')], b=[(-2, 1.4, 1.7, .9, 'g'), (2, .3, 1.6, 2.1, 'G')])
    f = F(m, 'f', z1); m.bx(x0 - .05, x1 + .05, 2.75, 5.0, z1 - .15, z1 + .12, 'METAL', bl, 0, ''); f.box(x0 + .1, x1 - .1, 2.80, 2.92, .13, .16, 'EMISSIVE', (.9, .96, 1), 30, 'b'); write(f, 'CLEANING', -.5, 3.45, .85, .15, WHITE, 'METAL', 60, bold=.2); f.box(3.1, 3.9, 3.4, 4.4, .12, .18, 'METAL', (.92, .75, .10), 20); write(f, '24', 3.5, 3.6, .55, .20, (.05, .1, .3)); roof(m, x0, x1, z0, z1 - .55, 3.5, 1.0, .3, 'metal', (.46, .48, .50), 'gable', infill=('SIDING', (.86, .87, .88), 0), axis='z')
    f.canopy(x0, x1, 2.62, 1.0, .10, (.75, .76, .78)); [m.cyl((x, 4.2, z), (x, 5.9 + e, z), .13, .13, 9, 'GALV') for x, z, e in ((2.2, -7.4, 0), (2.8, -8.2, .5))]; [m.cyl((x, 5.9 + e, z), (x, 6.05 + e, z), .22, .16, 9, 'GALV') for x, z, e in ((2.2, -7.4, 0), (2.8, -8.2, .5))]; m.lights += [(-2, 2.4, .5, 13, 15, 17, 12, .5), (2.2, 2.4, .5, 11, 13, 15, 12, .5)]; [m.bx(x - .4, x + .4, 2.58, 2.61, z1 + .5, z1 + .7, 'EMISSIVE', COOL, 60) for x in (-2, 2)]; m.box((-4.0, .7, -.45), (.28, .62, .02), 'METAL', bl, 0, .1); vend(m, 3.85, -.42, 0)
    if not m.lod: [f.box(-3.7 + k * .17, -3.6 + k * .17, 1.1, 2.0, -.08, -.07, 'SIDING', [(.8, .8, .78), (.2, .25, .4), (.6, .5, .4), (.15, .15, .16)][k * 7 % 4], 6) for k in range(9)]
    F(m, 'r', x1, z1).kit('pipe@.4,3.4 ac@4.4 vent@4.2,2.7 meter@7.2 lpg@9 vent@7.4,2.8', 3.4); F(m, 'l', x0, z1).kit('ac@4.6 ac@8 gas@9 pipe@9.5,3.4 vent@5,2.7 vent@8,2.7', 3.4); f.bracket(-4.3, 4.6)
put('sblaundromat', cleaning, 'suburb', 4.5, 5.3, 'shop,small')

def famiresu(m): # family restaurant: big orange mansard roof, ribbon of windows, tall sign beside the car park
    lot(m, -11, 11, -20, 0, .05, 'concrete'); x0, x1, z0, z1 = -10.2, 6.8, -19.2, -8.6; o = (.62, .22, .07); br = (.60, .44, .34); base(m, x0, x1, z0, z1, .5); body(m, x0, x1, z0, z1, .5, 3.5, 'SIDING', br, 5, fr=(.86, .84, .80), f=[(-7.4, 1.0, 4.4, 1.9, ''), (-2.7, 1.0, 4.4, 1.9, ''), (4.8, 1.0, 3.0, 1.9, '')], l=[(3, 1.0, 4.4, 1.9, ''), (8, 1.2, 1.7, 1.2, '')], r=[(3, 1.0, 4.4, 1.9, ''), (8.4, .55, 1.0, 2.0, 'D')], b=[(-6, 1.6, 1.7, .8, 'g'), (0, .5, 1.6, 2.1, 'Dw')])
    X0, X1, Z0, Z1 = x0 - .9, x1 + .9, z0 - .5, z1 + 1.0; T = (x0 + 1.4, x1 - 1.4, z0 + 1.7, z1 - 1.4); y0, y1 = 3.25, 5.3; m.w = 4
    for q in ([(X0, y0, Z1), (X1, y0, Z1), (T[1], y1, T[3]), (T[0], y1, T[3])], [(X1, y0, Z0), (X0, y0, Z0), (T[0], y1, T[2]), (T[1], y1, T[2])], [(X1, y0, Z1), (X1, y0, Z0), (T[1], y1, T[2]), (T[1], y1, T[3])], [(X0, y0, Z0), (X0, y0, Z1), (T[0], y1, T[3]), (T[0], y1, T[2])]): h = abs(q[0][0] - q[1][0]) > .1; m.poly(q, 'KAWARA', o, 1, [(v[0] if h else v[2], 0 if v[1] < 4 else 3.2) for v in q])
    m.w = 1; flat(m, *T, y1, .35, .12, 'METAL', (.85, .82, .74)); m.poly([(X0, y0 - .1, Z0), (X1, y0 - .1, Z0), (X1, y0 - .1, Z1), (X0, y0 - .1, Z1)], 'CONCRETE', (.75, .72, .66)); [m.bx(*q, y0 - .16, y0 + .02, *z, 'METAL', (.85, .82, .74), 0, '') for q, z in (((X0, X1), (Z1 - .04, Z1)), ((X0, X1), (Z0, Z0 + .04)), ((X0, X0 + .04), (Z0 + .04, Z1 - .04)), ((X1 - .04, X1), (Z0 + .04, Z1 - .04)))]
    e0, e1, ez = .2, 3.0, z1 + 1.5; body(m, e0, e1, z1 - .1, ez, .05, 3.3, 'SIDING', (.86, .82, .72), 6, fr=DARK, f=[(1.6, .1, 1.8, 2.3, 'S')], sides='flr'); roof(m, e0, e1, z1 - 3, ez, 3.3, 1.5, .45, 'tile', o, 'gable', 'z', infill=('SIDING', (.86, .82, .72), 6), ends=False); g = F(m, 'f', ez); g.sign(1, 5, 1.6, 2.62, 2.3, 34, .06, (.2, .06, .03), .06); g.lamp(.5, 2.0, real=None); g.lamp(2.7, 2.0, real=None)
    p = 9.6; m.bx(p - .22, p + .22, -.5, 9.4, -1.35, -.95, 'METAL', (.72, .28, .10)); s, b = F(m, 'f', -.72), F(m, 'b', -1.58); [q.sign(1, 5, a, 7.9, 2.6, 36, 0.02, (.85, .82, .74), .10) for q, a in ((s, p), (b, -p))]; m.bx(p - 1.35, p + 1.35, 7.0, 9.3, -1.55, -.75, 'METAL', (.85, .82, .74)); [q.box(a - 1.2, a + 1.2, 7.15, 7.75, .02, .05, 'EMISSIVE', (.95, .16, .06), 24) or write(q, 'OPEN 24H', a, 7.27, .34, .07, (1, .95, .7), 'EMISSIVE', 70) for q, a in ((s, p), (b, -p))]
    for k in range(7): x = -10.3 + k * 2.6; m.bx(x - .05, x + .05, .051, .067, -7.2, -2.4, 'METAL', (.78, .78, .75), 0, 'd'); k < 6 and m.box((x + 1.3, .12, -7.0), (.8, .07, .09), 'CONCRETE', (.62, .62, .60))
    hedge(m, -10, -.2, z1 + .15, z1 + .6, .05, .95, n=230 if not m.lod else 0); hedge(m, 3.4, 6.7, z1 + .15, z1 + .6, .05, .95, n=80 if not m.lod else 0); step(m, .3, 2.9, .5, (.12,), ez); m.lights += [(-6, 3.0, z1 + 1.6, 16, 11, 6, 15, .6), (1.6, 3.0, ez + .8, 18, 12, 6, 13, .4), (5, 3.0, z1 + 1.6, 16, 11, 6, 14, .6), (p, 7.4, .8, 22, 9, 4, 16, 1)]; F(m, 'f', Z1 - .02).led(X0 + .1, X1 - .1, y0 - .2, .0, WARM, 40, .035)
    [m.bx(x - .8, x + .8, y1 + .05, y1 + 1.1, z - .6, z + .6, 'METAL', (.68, .69, .68)) for x, z in ((-6, -15), (-3.5, -15), (1, -14.5))]; m.cyl((3.4, y1, -16), (3.4, y1 + 1.4, -16), .28, .28, 10, 'GALV'); F(m, 'r', x1, z1).kit('ac@6.2 lpg@9.6 meter@7.2 vent@6.4,2.9', 3.4); F(m, 'l', x0, z1).kit('ac@6 pipe@10,3.2 vent@6.4,2.9', 3.4); bike(m, 4.4, -6.6, 1.5); bike(m, 5.1, -6.6, 1.6, (.2, .3, .5))
put('sbfamiresu', famiresu, 'suburb', 11, 10, 'shop', 'mid', boxes=[(-1.7, -13.9, 8.5, 5.3, -2.5, 5.5), (1.6, -7.9, 1.4, .8, -2.5, 4.5), (9.6, -1.15, .3, .3, 0, 9)])

def supermarket(m): # small supermarket: glass front under a deep canopy, green band, trolleys, roof plant
    x0, x1, z0, z1 = -11.5, 11.5, -19, -3.0; gr = (.06, .42, .20); lot(m, -12, 12, -19.4, 0, .05, 'concrete'); base(m, x0, x1, z0, z1, .15); body(m, x0, x1, z0, z1, .15, 6.0, 'SIDING', (.84, .83, .79), 4, fr=(.75, .76, .77), f=[(-7.4, .3, 7.2, 2.8, 'S'), (.6, .18, 5.4, 3.0, 'S'), (7.6, .3, 6.0, 2.8, 'S')], r=[(4, 1.5, 2, .8, 'g'), (11, .2, 3.0, 3.0, 'G')], l=[(5, 3.6, 2, .8), (10, 3.6, 2, .8)], b=[(-6, .2, 3.6, 3.4, 'G'), (0, .2, .9, 2.0, 'Dw'), (5, 3, 2, .8, 'g')])
    f = F(m, 'f', z1); f.box(x0 - .1, x1 + .1, 3.75, 6.5, -.25, .30, 'METAL', (.84, .84, .82), 0, ''); f.box(x0 - .12, x1 + .12, 3.8, 4.15, .30, .34, 'METAL', gr, 26); f.box(x0 - .12, x1 + .12, 4.17, 4.27, .30, .34, 'METAL', (.90, .55, .05), 30); f.sign(1, 2, -.2, 4.5, 6.8, 34, .42, (.05, .2, .1), .1); write(f, 'FRESH', 7.8, 4.75, 1.0, .33, gr, 'METAL', 14); write(f, '米', -8.6, 4.65, 1.25, .33, (.75, .10, .05), 'METAL', 14)
    f.canopy(x0, x1, 3.42, 2.3, .22, (.78, .79, .78)); [m.bx(x - .09, x + .09, 0, 3.42, z1 + 2.0, z1 + 2.18, 'METAL', (.75, .76, .76)) for x in (-11.2, -5.6, 5.6, 11.2)]; [m.bx(x - .6, x + .6, 3.38, 3.41, z1 + 1.0, z1 + 1.14, 'EMISSIVE', COOL, 60) for x in (-9, -6, -3, 0, 3, 6, 9)]; m.lights += [(x, 3.2, z1 + 1.5, 24, 27, 29, 15, .8) for x in (-8, 0, 8)]; flat(m, x0, x1, z0, z1 - .3, 6.0, .4, .15, 'METAL', (.72, .72, .70))
    for k in range(6): # trolleys pushed together
        x = -5.0 + k * .28; q = V(x, 0, z1 + .7); [m.box((x, .62, q.z + s * .24), (.30, .16, .008), 'GALV') for s in (1, -1)]; m.box((x + .30, .62, q.z), (.008, .16, .24), 'GALV'); m.box((x, .46, q.z), (.30, .008, .24), 'GALV'); m.box((x - .36, .92, q.z), (.02, .02, .25), 'METAL', gr); [m.box((x - .30, .5, q.z + s * .23), (.012, .44, .012), 'GALV') for s in (1, -1)]
    r = dice(5); [m.box((3.9 + (k % 4) * .62, .32 + .0 * k, z1 + .55 + .5 * (k // 4)), (.28, .28, .22), 'METAL', r.choice([(.55, .33, .12), (.10, .35, .20), (.62, .60, .55)]), 0, 0) for k in range(8)]; [m.box((3.9 + (k % 4) * .62 + r.uniform(-.17, .17), .62, z1 + .55 + .5 * (k // 4) + r.uniform(-.12, .12)), (.06, .05, .06), 'SIDING', [(.80, .35, .05), (.70, .08, .05), (.45, .60, .12), (.80, .70, .15)][k % 4], 6, r.random()) for k in range(8) for _ in range(5)] if not m.lod else None
    vend(m, 10.9, z1 + .5, 0); vend(m, 9.85, z1 + .5, 1); vend(m, 8.8, z1 + .5, 2); [bike(m, -10.8 + .62 * k, -1.2, 0.05 * (k % 3), [(.45, .05, .05), (.6, .6, .6), (.12, .2, .4), (.75, .6, .1)][k % 4]) for k in range(3)]; [m.bx(x - 1.0, x + 1.0, 6.1, 7.4, z - .7, z + .7, 'METAL', (.68, .69, .68)) for x, z in ((-7, -9), (-4, -9), (5, -12), (8, -12))]; [m.cyl((x, 7.4, z), (x, 7.44, z), .5, .5, 12, 'METAL', (.08, .08, .08)) for x, z in ((-7, -9), (-4, -9), (5, -12), (8, -12))]
    m.bx(-11.4, -11.16, -.4, 8.2, -.9, -.66, 'METAL', gr); m.bx(-11.9, -10.65, 5.4, 8.1, -.95, -.6, 'METAL', (.84, .84, .82)); [F(m, c, z).sign(0, 15, a, 5.45, .62, 32, .02, gr, .03) for c, z, a in (('f', -.6, -11.28), ('b', -.95, 11.28))]; F(m, 'r', x1, z1).kit('ac@7 ac@8.2 pipe@.5 meter@14 lpg@13.2 vent@6,4', 6); F(m, 'l', x0, z1).kit('pipe@.5 pipe@15 ac@3 ac@4.2 ac@5.4', 6)
put('sbsuper', supermarket, 'suburb', 12, 9.7, 'shop,corner', 'mid', boxes=[(0, -11, 11.5, 8, -2.5, 6.5), (-11.2, -.9, .2, .2, 0, 3.4), (-5.6, -.9, .12, .12, 0, 3.4), (5.6, -.9, .12, .12, 0, 3.4), (11.2, -.9, .2, .2, 0, 3.4)])

def petrol(m): # petrol station: canopy with 5 m clear height, two islands, office with a service bay
    lot(m, -11, 11, -18, 0, .05, 'concrete'); red, w = (.78, .06, .04), (.86, .86, .85); x0, x1, z0, z1 = -10.4, 10.4, -17.6, -12.4; base(m, x0, x1, z0, z1, .12); body(m, x0, x1, z0, z1, .12, 4.2, 'SIDING', w, 4, fr=(.7, .71, .72), f=[(-6.6, .2, 6.6, 2.6, 'S'), (-1.4, .15, 1.8, 2.3, 'S'), (3.3, .12, 3.8, 3.3, 'O'), (8.0, .12, 3.8, 3.3, 'Gv')], r=[(2.4, 1.6, 1.7, .8, 'g')], l=[(2.4, 1.2, 1.7, 1.2)], b=[(-5, 1.8, 1.7, .8, 'g'), (5, 1.8, 1.7, .8, 'g')]); f = F(m, 'f', z1); f.box(x0 - .05, x1 + .05, 3.45, 4.5, -.1, .12, 'METAL', red, 6, ''); write(f, 'SERVICE', 5.7, 3.68, .55, .14, WHITE, 'METAL', 55); flat(m, x0, x1, z0, z1 - .1, 4.2, .28, .1, 'METAL', w)
    cx0, cx1, cz0, cz1, cy = -9.0, 9.0, -12.0, -2.2, 5.05; m.bx(cx0, cx1, cy, cy + .95, cz0, cz1, 'METAL', w, 0, 'd'); m.poly([(cx0, cy, cz0), (cx1, cy, cz0), (cx1, cy, cz1), (cx0, cy, cz1)], 'METAL', (.80, .81, .81))
    for c, p, q in (('f', cz1, (cx0, cx1)), ('r', cx1, (-cz1, -cz0)), ('l', cx0, (cz0, cz1)), ('b', cz0, (-cx1, -cx0))): s = F(m, c, p); s.box(q[0] - .02, q[1] + .02, cy + .30, cy + .72, .0, .05, 'METAL', red, 34); s.box(q[0] - .02, q[1] + .02, cy + .10, cy + .16, .0, .04, 'EMISSIVE', (.95, .97, 1), 34)
    write(F(m, 'f', cz1), 'KAMOME OIL', -4.4, cy + .33, .36, .075, WHITE, 'METAL', 60); [m.bx(x - .22, x + .22, -.3, cy, z - .22, z + .22, 'METAL', w, 0, 'ud') for x in (-5.2, 5.2) for z in (-7.1,)]
    for x in (-5.2, 5.2): # island with two pumps
        m.bx(x - .6, x + .6, -.2, .20, -10.2, -4.0, 'CONCRETE', (.62, .62, .60)); m.bx(x - .62, x + .62, .10, .16, -10.22, -3.98, 'METAL', (.80, .62, .05), 0, 'ud')
        for z in (-9.0, -5.2):
            m.bx(x - .28, x + .28, .20, 1.95, z - .45, z + .45, 'METAL', w); m.bx(x - .29, x + .29, 1.62, 1.97, z - .46, z + .46, 'METAL', red, 12)
            for s in (1, -1): p = F(m, 'r' if s > 0 else 'l', x + s * .28); a = -z if s > 0 else z; p.quad(a - .25, a + .25, 1.15, 1.45, .02, 'EMISSIVE', (.35, .7, .45), 14); [p.box(a + e - .05, a + e + .05, .75, 1.05, 0, .08, 'METAL', q) for e, q in ((-.28, (.75, .55, .04)), (0, (.7, .05, .04)), (.28, (.05, .35, .12)))]; m.lod or [p.tube([(a + e, .8, .06), (a + e, .38, .16), (a + e * 1.3, .42, .12), (a + e * 1.4, 1.1, .05)], .016, 5, 'RUBBER', WHITE, 1) for e in (-.28, 0, .28)]
        [m.cyl((x, .0, z), (x, .95, z), .06, .06, 8, 'METAL', (.80, .62, .05)) for z in (-10.0, -4.2)]
    [m.bx(x - .55, x + .55, cy - .025, cy - .004, z - .25, z + .25, 'EMISSIVE', (.95, .98, 1), 80, 'u') for x in (-7.2, -2.6, 2.6, 7.2) for z in (-9.6, -5.0)]; m.lights += [(x, cy - .3, z, 52, 56, 60, 17, .7) for x in (-5.2, 5.2) for z in (-9.4, -4.8)]
    p = 10.3; m.bx(p - .14, p + .14, -.4, 7.4, -.85, -.6, 'METAL', w); m.bx(p - .62, p + .62, 2.6, 7.2, -.95, -.5, 'METAL', w)
    for c, z, a in (('f', -.5, p), ('b', -.95, -p)):
        s = F(m, c, z); s.box(a - .56, a + .56, 5.7, 7.1, 0, .03, 'METAL', red, 34); write(s, 'GAS', a, 6.2, .36, .05, WHITE, 'METAL', 60); [s.box(a - .54, a + .54, y, y + .72, 0, .03, 'METAL', (.04, .04, .05)) or write(s, n, a, y + .16, .38, .05, q, 'EMISSIVE', 60) for y, n, q in ((4.75, '168', (1, .25, .1)), (3.85, '179', (1, .7, .1)), (2.95, '147', (.2, 1, .35)))]
    [m.cyl((x, .06, -11.9), (x, .30, -11.9), .30, .30, 12, 'RUBBER', WHITE, 1) or m.cyl((x, .30, -11.9), (x, .54, -11.9), .30, .30, 12, 'RUBBER', WHITE, 1) for x in (.4, 1.1)]; vend(m, -10.0, -11.95, 1); m.bx(3.3 - 1.7, 3.3 + 1.7, 3.0, 3.04, -13.3, -13.1, 'EMISSIVE', COOL, 40) if m.lod < 2 else None; blockwall(m, -18, -12, -10.9, 1.7, .06, False, (.62, .62, .60), 'x'); blockwall(m, -18, -12, 10.9, 1.7, .06, False, (.62, .62, .60), 'x'); f.bracket(-10, 4.1)
put('sbpetrol', petrol, 'suburb', 11, 9, 'shop,corner', 'mid', boxes=[(0, -15, 10.4, 2.6, -2.5, 4.4), (-5.2, -7.1, .6, 3.1, -1, 2), (5.2, -7.1, .6, 3.1, -1, 2), (0, -7.1, 9, 4.9, 5.05, 6), (10.3, -.72, .62, .25, 0, 7.4)])

def workshop(m): # car repair: three bays, one shutter half down, office upstairs, stacks of tyres
    x0, x1, z0, z1 = -7.4, 7.4, -11.5, -1.8; c = (.62, .66, .68); lot(m, -7.6, 7.6, -11.7, 0, .05, 'concrete'); body(m, x0, x1, z0, z1, .05, 5.6, 'SIDING', c, 4, fr=(.45, .46, .46), f=[(-5.1, .1, 3.8, 3.2, 'O'), (-.9, .1, 3.8, 3.2, 'O'), (2.9, .1, 2.8, 3.2, 'Gv'), (6.0, .15, 1.8, 2.3, 'S'), (3.6, 4.0, 1.7, 1.0), (6.0, 4.0, 1.7, 1.0)], l=[(3, 3.4, 1.7, 1.0, 'g'), (7, 3.4, 1.7, 1.0, 'g')], r=[(2, 4, 1.2, 1), (6, 1.4, 1.7, 1.0, 'g')], b=[(-4, 1.8, 1.7, 1), (3, .1, .9, 2, 'D')]); base(m, x0, x1, z0, z1, .3); roof(m, x0, x1, z0, z1, 5.6, 1.1, .3, 'metal', (.30, .36, .42), 'gable', infill=('SIDING', c, 4))
    f = F(m, 'f', z1); f.box(x0 + .1, 1.35, 3.55, 5.2, .0, .16, 'METAL', (.08, .10, .14), 0, ''); f.sign(1, 11, -3.0, 3.78, 4.6, 32, .24, (.08, .10, .14)); f.quad(-2.8, 1.0, 2.0, 3.3, -.05, 'SIDING', (.6, .62, .62), 0) if m.lod < 2 else None; f.canopy(5.0, 7.0, 2.62, .9, .08, (.35, .36, .38)); [f.box(a - .5, a + .5, 3.32, 3.38, -.6, -.5, 'EMISSIVE', COOL, 70) for a in (-5.1, -.9)]; m.lights += [(-5.1, 3.0, -1.4, 20, 22, 24, 13, .5), (-.9, 1.8, -1.2, 14, 15, 16, 10, .5), (6, 2.4, -.8, 12, 11, 8, 9, .3)]
    if m.lod < 2: # inside of the open bays
        f.quad(-7, 1, .06, 3.3, -3.4, 'CONCRETE', (.40, .40, .38)); m.poly([(-7, .056, -5.2), (1, .056, -5.2), (1, .056, z1), (-7, .056, z1)], 'CONCRETE', (.36, .36, .35)); [m.bx(x - .10, x + .10, .05, 2.6, -4.4, -4.1, 'METAL', (.10, .22, .50)) for x in (-6.5, -3.7)]; m.bx(-2.4, -1.0, .06, .95, -5.1, -4.6, 'METAL', (.62, .08, .06)); [f.box(-6.6 + k * .5, -6.3 + k * .5, 1.4, 1.7 + .1 * (k % 3), -3.38, -3.3, 'METAL', [(.7, .6, .1), (.6, .1, .08), (.7, .7, .7)][k % 3]) for k in range(8)]
    for x, z, n in ((1.35, -1.35, 5), (1.98, -1.30, 4), (1.62, -.78, 3), (-7.2, -1.3, 3)):
        for k in range(n): m.cyl((x + .02 * (k % 2), .05 + k * .2, z), (x + .02 * (k % 2), .24 + k * .2, z), .31, .31, 12, 'RUBBER', WHITE, 1); (k == n - 1) and m.cyl((x + .02 * (k % 2), .24 + k * .2, z), (x + .02 * (k % 2), .246 + k * .2, z), .17, .17, 10, 'METAL', (.02, .02, .02))
    m.cyl((4.62, .05, -1.35), (4.62, .93, -1.35), .28, .28, 12, 'METAL', (.10, .22, .45))
    F(m, 'r', x1, z1).kit('pipe@.4 ac@3.4 meter@1 vent@3,3 lpg@8 acw@4.4,3.4', 5.5); F(m, 'l', x0, z1).kit('pipe@.4 pipe@9 vent@5,4.4', 5.5); f.bracket(7.0, 5.3); [m.box((x, .5, -.3), (.28, .45, .02), 'METAL', (.80, .62, .05), 0, .1) for x in (3.4,)]; [m.cyl((x, 6.4, -7), (x, 7.0, -7), .25, .25, 10, 'GALV') for x in (-4, 1)]
put('sbgarage', workshop, 'suburb', 7.6, 5.85, 'shop', 'mid', boxes=[(0, -8.4, 7.4, 3.2, -2.5, 6.5), (1.3, -3.4, .3, 1.7, -1, 5), (4.6, -3.4, 2.8, 1.7, -2.5, 6), (-7.2, -3.4, .2, 1.7, -2.5, 5)])

def kinder(m): # kindergarten: low wings in ice-cream colours, clock tower, yard with a slide behind a rainbow fence
    lot(m, -10.5, 10.5, -19, 0, .06, 'gravel'); cr = (.88, .82, .68); a = (-10, 10, -18.4, -11.2); base(m, *a, .3); C = [(.80, .28, .24), (.86, .62, .16), (.28, .56, .34), (.24, .46, .70)]; body(m, *a, .3, 3.6, 'SIDING', cr, 6, fr=(.80, .78, .72), f=[(x, .35, 2.6, 2.3, '') for x in (-8.3, -5.3, 5.3, 8.3)], l=[(2, 1.2, 1.7, 1.2), (5, 1.4, 1.2, .8)], r=[(2, 1.2, 1.7, 1.2), (5, 1.4, 1.2, .8, 'g')], b=[(-7, 1.4, 1.7, 1), (-3, 1.4, 1.7, 1), (3, 1.4, 1.7, 1), (7, .3, .9, 2, 'D')])
    roof(m, -10, -2.2, *a[2:], 3.6, 2.0, .7, 'metal', (.60, .22, .16), 'gable', infill=('SIDING', cr, 6)); roof(m, 2.2, 10, *a[2:], 3.6, 2.0, .7, 'metal', (.60, .22, .16), 'gable', infill=('SIDING', cr, 6)); t = (-2.2, 2.2, -16.4, -10.4); body(m, *t, .3, 7.0, 'SIDING', (.86, .70, .44), 6, fr=(.80, .78, .72), f=[(0, .32, 2.4, 2.4, 'S'), (0, 3.5, 1.7, 1.2)], l=[(1.5, 4.6, .8, .8)], r=[(1.5, 4.6, .8, .8)]); roof(m, *t, 7.0, 2.3, .5, 'metal', (.20, .40, .50), 'hip'); base(m, *t, .3, (.6, .5, .4)) if m.lod < 2 else None
    f = F(m, 'f', -10.4); f.cyl((0, 5.9, 0), (0, 5.9, .06), .62, .62, 20, 'METAL', (.90, .90, .86), 14); [m.poly([f.P(*q, .08) for q in p], 'METAL', DARK) for p in ([(-.03, 5.85), (.03, 5.85), (.03, 6.35), (-.03, 6.35)], [(-.03, 5.86), (.33, 6.08), (.30, 6.14), (-.03, 5.94)])]; [f.box(math.sin(k * .5236) * .5 - .025, math.sin(k * .5236) * .5 + .025, 5.875 + math.cos(k * .5236) * .5, 5.925 + math.cos(k * .5236) * .5, .06, .075, 'METAL', DARK) for k in range(12)] if not m.lod else None; f.canopy(-2.0, 2.0, 2.9, 1.8, .14, C[3]); [m.cyl((x, 0, -8.8), (x, 2.9, -8.8), .08, .08, 9, 'METAL', C[1]) for x in (-1.8, 1.8)]
    g = F(m, 'f', a[3]); [g.box(x - 1.45, x + 1.45, 2.75, 3.05, .0, .05, 'METAL', C[k]) for k, x in enumerate((-8.3, -5.3, 5.3, 8.3))]; [m.bx(p, q, .22, .30, a[3], a[3] + 1.3, 'WOOD', CEDAR) for p, q in ((-9.8, -2.3), (2.3, 9.8))]; [m.bx(x - .06, x + .06, 0, 3.2, a[3] + 1.2 - .06, a[3] + 1.2 + .06, 'WOOD', CEDAR) for x in (-9.7, -6.0, -2.6, 2.6, 6.0, 9.7)]; [m.bx(p, q, 3.18, 3.26, a[3] - .0, a[3] + 1.5, 'METAL', (.60, .22, .16)) for p, q in ((-10, -2.25), (2.25, 10))]
    m.bx(-10.4, -2.2, -2.5, .45, -.30, -.10, 'CONCRETE', (.66, .62, .54), 0, 'd'); m.bx(2.2, 10.4, -2.5, .45, -.30, -.10, 'CONCRETE', (.66, .62, .54), 0, 'd')
    for s in (-1, 1):
        n = 28 if not m.lod else 10
        for k in range(n): x = s * (2.45 + 7.85 * k / (n - 1)); w = .055 if not m.lod else .12; m.w = 2; F(m, 'f', -.2).box(x - w, x + w, .45, 1.25 + .12 * math.sin(k * 1.3), -.02, .02, 'METAL', C[k % 4], 0, 'd') if not m.lod else F(m, 'f', -.2).quad(x - w, x + w, .45, 1.25, 0, 'METAL', C[k % 4]); m.w = 1
        m.bx(min(s * 2.3, s * 10.4), max(s * 2.3, s * 10.4), .8, .86, -.24, -.22, 'METAL', (.8, .78, .72)); m.bx(s * 2.2 - .22, s * 2.2 + .22, -2.5, 1.7, -.42, .02, 'SIDING', (.86, .70, .44), 6); m.box((s * 2.2, 1.82, -.2), (.13, .13, .13), 'EMISSIVE', WARM, 50)
    m.add(slide(m.lod), (6.3, .06, -5.6), .5); m.add(swing(m.lod), (-6.4, .06, -5.0), .1); m.bx(-3.4, -1.2, .0, .26, -4.4, -2.4, 'WOOD', (.55, .4, .28)); m.bx(-3.25, -1.35, .10, .275, -4.25, -2.55, 'SAND', (.76, .68, .52)); tree(m, 9.3, -8.2, 5.0, 1.7, 0, (.50, .60, .30), 260, 7); tree(m, -9.4, -8.6, 4.4, 1.5, 0, (.70, .46, .52), 230, 9); leaves(m, (-9, .4, -1.2), (.9, .5, .45), 50, .15); m.lights += [(0, 2.6, -8.9, 15, 10, 5.5, 13, .4), (-2.2, 1.9, .3, 6, 4, 2, 7, .2), (2.2, 1.9, .3, 6, 4, 2, 7, .2)]
    F(m, 'r', 10, a[3]).kit('ac@3.6 pipe@.4,3.5 lpg@6.4 meter@3.3', 3.5); F(m, 'l', -10, a[3]).kit('ac@3.4 ac@6.2 pipe@.4,3.5', 3.5); [m.cyl((x, 0, -1.0), (x, 5.4, -1.0), .035, .03, 6, 'METAL', (.8, .8, .8)) for x in (3.4,)]; [F(m, 'f', -1.0).quad(3.44, 4.2, 4.7, 5.2, 0, 'SIDING', (.85, .85, .82), 6)]; m.cyl((3.82, 4.95, -1.012), (3.82, 4.95, -.988), .15, .15, 12, 'SIDING', (.75, .05, .05), 6)
def slide(lod, col=(.80, .16, .12)):
    m = H(lod); y = 1.7; pc = (.22, .42, .70); [m.cyl((x, -.3, z), (x, y + .75, z), .035, .035, 7, 'METAL', pc) for x in (-.36, .36) for z in (-.4, .4)]; m.bx(-.38, .38, y - .05, y, -.42, .42, 'METAL', (.75, .62, .12)); [m.cyl((x, y + .72, -.4), (x, y + .72, .4), .025, .025, 6, 'METAL', pc, 0, False) for x in (-.36, .36)]; [m.cyl((x, y + .38, -.4), (x, y + .38, .4), .02, .02, 6, 'METAL', pc, 0, False) for x in (-.36, .36)]
    P = [(.42, y - .01), (.75, y - .10), (2.3, .42), (2.75, .26), (3.15, .24)]
    for (z, a), (w, b) in zip(P, P[1:]): m.poly([(-.27, b, w), (.27, b, w), (.27, a, z), (-.27, a, z)], 'GALV'); [m.poly([(x, b - .05, w), (x, a - .05, z), (x, a + .20, z), (x, b + .20, w)][::int(s)], 'METAL', col) for x, s in ((.285, 1), (-.285, -1))]
    [m.cyl((x, -.2, 3.0), (x, .24, 3.0), .025, .025, 5, 'METAL', pc) for x in (-.26, .26)]; [m.cyl((x, -.2, -1.15), (x, y + .5, -.45), .025, .025, 6, 'METAL', pc, 0, False) for x in (-.27, .27)]; [m.cyl((-.27, .16 + k * .26, -1.03 + k * .098), (.27, .16 + k * .26, -1.03 + k * .098), .017, .017, 5, 'METAL', (.75, .62, .12), 0, False) for k in range(6)]; return m
def swing(lod, col=(.78, .60, .10)):
    m = H(lod); [m.cyl((s * 1.75 + s * .15, -.3, z), (s * 1.75, 2.35, 0), .038, .038, 7, 'METAL', col, 0, False) for s in (1, -1) for z in (-.95, .95)]; m.cyl((-1.82, 2.35, 0), (1.82, 2.35, 0), .042, .042, 7, 'METAL', col)
    for x, a in ((-.8, .12), (.8, -.05)):
        for e in (-.21, .21): m.cyl((x + e, 2.33, 0), (x + e, .48, a * 1.9), .009, .009, 4, 'GALV', WHITE, 0, False)
        m.box((x, .46, a * 1.9), (.25, .02, .10), 'RUBBER', WHITE, 1)
    return m
put('sbkinder', kinder, 'suburb', 10.5, 9.5, 'garden', 'mid', boxes=[(0, -14.8, 10, 3.6, -2.5, 5.5), (0, -10.8, 2.2, .5, -2.5, 8), (-6.3, -.2, 4.1, .15, -2.5, 1.3), (6.3, -.2, 4.1, .15, -2.5, 1.3)])

def sento(m): # public bath: temple-like entrance hall, high bath hall with clerestory, brick chimney
    x0, x1, z0, z1 = -6.6, 6.6, -9.0, -1.8; pl = (.84, .80, .70); base(m, x0, x1, z0, z1, .45); body(m, x0, x1, z0, z1, .45, 3.9, 'SIDING', pl, 6, fr=TIMBER, f=[(-4.7, 1.0, 2.4, 1.6, 'g'), (4.7, 1.0, 2.4, 1.6, 'g'), (-1.1, .5, 1.6, 2.2, 'T'), (1.1, .5, 1.6, 2.2, 'T')], l=[(2.4, 1.2, 1.7, 1.2, 'g')], r=[(2.4, 1.2, 1.7, 1.2, 'g')], sides='flr'); roof(m, x0, x1, z0, z1, 3.9, 2.5, .95, 'tile', GREYTILE, 'iri', infill=('SIDING', pl, 6))
    f = F(m, 'f', z1); [f.box(a - .08, a + .08, .45, 3.9, 0, .05, 'WOOD', TIMBER) for a in (-6.5, -3.2, -2.15, 0, 2.15, 3.2, 6.5)]; f.box(x0, x1, 2.85, 3.02, 0, .06, 'WOOD', TIMBER); f.box(-6.5, -3.2, .45, .95, 0, .03, 'SIDING', (.30, .22, .16), 2); f.box(3.2, 6.5, .45, .95, 0, .03, 'SIDING', (.30, .22, .16), 2)
    # curved karahafu porch
    hw, zf, zb, n = 2.75, -.1, z1 - .3, 12 if m.lod == 0 else 6 if m.lod == 1 else 4; Y = lambda u: 3.35 + 1.05 * (math.cos(u * pi) * .5 + .5) ** .8 + .22 * abs(u) ** 6; m.w = 4
    for k in range(n): u, v = -1 + 2 * k / n, -1 + 2 * (k + 1) / n; m.poly([(u * hw, Y(u), zf), (v * hw, Y(v), zf), (v * hw, Y(v), zb), (u * hw, Y(u), zb)][::1], 'KAWARA', GREYTILE, 0); m.poly([(u * hw, Y(u) - .24, zf), (v * hw, Y(v) - .24, zf), (v * hw, Y(v), zf), (u * hw, Y(u), zf)], 'WOOD', TIMBER); m.lod < 2 and m.poly([(u * hw, Y(u) - .24, zb), (v * hw, Y(v) - .24, zb), (v * hw, Y(v) - .24, zf), (u * hw, Y(u) - .24, zf)], 'WOOD', CEDAR); m.poly([(u * 2.2, 3.12, zf - .22), (v * 2.2, 3.12, zf - .22), (v * 2.2, Y(v * .8) - .2, zf - .22), (u * 2.2, Y(u * .8) - .2, zf - .22)], 'SIDING', pl, 6)
    m.w = 1; m.cyl((0, Y(0) + .06, zf + .08), (0, Y(0) + .06, zb), .11, .11, 7, 'KAWARA', GREYTILE); m.bx(-2.35, 2.35, 2.95, 3.15, zf - .32, zf - .12, 'WOOD', TIMBER); [m.bx(x - .10, x + .10, .1, 3.0, zf - .32, zf - .12, 'WOOD', TIMBER) for x in (-2.2, 2.2)]; [m.box((x, .1, zf - .22), (.18, .16, .18), 'ROCK') for x in (-2.2, 2.2)]
    g = F(m, 'f', zf - .12)
    for k in range(4): a = -1.95 + k * .985; m.poly([g.P(a, 2.08, .03 + .03 * (k % 2)), g.P(a + .95, 2.08, .05), g.P(a + .95, 2.92, .0), g.P(a, 2.92, .0)], 'SIDING', (.07, .12, .32), 6); write(g, 'ゆ', a + .475, 2.2, .56, .07, (.88, .86, .80), 'SIDING', 6)
    step(m, -2.1, 2.1, .9, (.16, .32, .46), z1, (.56, .55, .52)); [m.cyl((x, 2.35, .05 - .22), (x, 2.85, .05 - .22), .17, .17, 10, 'EMISSIVE', (1, .60, .30), 22) for x in (-2.55, 2.55)]; m.lights += [(0, 2.7, .6, 18, 10.5, 4.6, 12, .4), (-4.7, 2.4, -.6, 7, 5, 2.6, 8, .3)]
    h = (-5.6, 5.6, -17.2, -9.0); base(m, *h, .4); body(m, *h, .4, 5.6, 'SIDING', (.72, .74, .72), 4, fr=ALU, l=[(2.4, 3.9, 2.0, .9), (5.6, 3.9, 2.0, .9), (4, 1.4, .8, .8, 'g')], r=[(2.4, 3.9, 2.0, .9), (5.6, 3.9, 2.0, .9), (4, .4, .9, 2, 'D')], b=[(-2.5, 3.9, 2.0, .9), (2.5, 3.9, 2.0, .9)], sides='blr'); roof(m, *h, 5.6, 1.7, .4, 'metal', (.34, .44, .42), 'gable', 'z', infill=('SIDING', (.72, .74, .72), 4)); c = (-1.5, 1.5, -15.4, -11.6); body(m, *c, 6.6, 7.8, 'SIDING', (.72, .74, .72), 4, fr=ALU, l=[(1.9, 7.15, 3.0, .5, 'n')], r=[(1.9, 7.15, 3.0, .5, 'n')]); roof(m, *c, 7.8, .5, .3, 'metal', (.34, .44, .42), 'gable', 'z', infill=('SIDING', (.72, .74, .72), 4))
    m.w = 8; m.cyl((4.4, -.5, -15.6), (4.4, 17.0, -15.6), .62, .42, 14, 'SIDING', (.62, .42, .32), 6); m.w = 1; [m.cyl((4.4, y, -15.6), (4.4, y + .12, -15.6), q, q, 14, 'METAL', (.32, .30, .28)) for y, q in ((4, .61), (8, .56), (12, .51), (16.6, .47))]; [m.box((4.4, .8 + k * .4, -14.93 - k * .0046), (.17, .012, .04), 'METAL', (.4, .3, .25)) for k in range(38)] if not m.lod else None; m.bx(5.6, 6.6, .0, 2.2, -16.6, -13.6, 'RUST', (.55, .36, .26), 1); shed(m, 5.5, 6.7, -16.8, -13.4, 2.3, 2.3, (.45, .33, .26), 'rust')
    [m.bx(5.65, 6.5, .02 + .14 * k, .15 + .14 * k, -13.2 + .1 * (k % 2), -11.4, 'WOOD', (.46, .34, .24)) for k in range(7)]; vend(m, 5.9, -.95, 0); vend(m, 4.85, -.95, 1); bike(m, -5.4, -.8, 1.4); bike(m, -4.7, -.75, 1.55, (.5, .5, .5)); pots(m, -4.0, -2.8, -1.2, 2); F(m, 'r', x1, z1).kit('ac@4.5 pipe@.3,3.6 meter@5.6 vent@5,3', 3.7); F(m, 'l', x0, z1).kit('ac@5 pipe@.3,3.6 gas@6.4', 3.7); f.bracket(6.3, 3.4)
put('sbsento', sento, 'suburb', 6.7, 8.6, 'shop', 'mid', boxes=[(0, -5.4, 6.6, 3.6, -2.5, 6), (0, -13.1, 5.6, 4.1, -2.5, 7.5), (4.4, -15.6, .6, .6, 0, 17), (2.2, -.32, .2, .2, 0, 3), (-2.2, -.32, .2, .2, 0, 3)])

def hall(m): # community hall: one storey under a broad roof, notice board, old fire bell on a ladder mast
    x0, x1, z0, z1 = -6.2, 6.2, -10.4, -2.0; c = (.80, .76, .66); base(m, x0, x1, z0, z1, .45); body(m, x0, x1, z0, z1, .45, 3.5, 'SIDING', c, 6, fr=ALU, f=[(3.6, .5, 1.8, 2.1, 'T'), (-3.9, .55, 2.6, 2.0, 's'), (-.8, .55, 2.6, 2.0, 's')], l=[(2.4, .55, 2.6, 2.0, 's'), (6.4, 1.4, .8, .8)], r=[(3, 1.4, 1.2, .9, 'g'), (6, 1.4, .7, .7, 'g')], b=[(-3, 1.3, 1.7, 1), (2, 1.3, 1.7, 1)]); roof(m, x0, x1, z0, z1, 3.5, 2.6, .9, 'tile', BLUETILE, 'hip'); f = F(m, 'f', z1); f.box(x0, x1, .45, .95, 0, .03, 'SIDING', (.34, .26, .20), 2) if m.lod < 2 else None
    roof(m, 2.1, 5.1, -4.5, -.7, 3.0, 1.1, .35, 'tile', BLUETILE, 'gable', 'z', infill=('SIDING', c, 6)); [m.bx(x - .08, x + .08, .0, 3.0, -.95, -.79, 'WOOD', TIMBER) for x in (2.3, 4.9)]; m.bx(2.1, 5.1, 2.82, 3.02, -.95, -.79, 'WOOD', TIMBER); step(m, 2.5, 4.7, .75, (.16, .32, .46), z1); f.box(2.36, 2.62, .9, 2.5, .02, .07, 'WOOD', (.62, .48, .32)); write(f, '集会所', 2.49, 2.18, .22, .085, (.06, .05, .05), tall=True); f.lamp(3.6, 2.8, real=(11, 8, 4.5), rad=9)
    m.bx(-5.2, -2.6, .9, 2.0, -.62, -.50, 'METAL', (.30, .34, .32)); [m.bx(x - .04, x + .04, -.3, 2.1, -.60, -.52, 'METAL', (.3, .34, .32)) for x in (-5.1, -2.7)]; m.bx(-5.35, -2.45, 2.1, 2.16, -.85, -.3, 'METAL', (.3, .34, .32)); r = dice(3); [F(m, 'f', -.5).quad(x, x + w, y, y + h, .02, 'SIDING', q, 6) for x, y, w, h, q in ((-5.05, 1.1, .4, .7, (.85, .85, .8)), (-4.5, 1.2, .55, .4, (.80, .72, .3)), (-3.8, 1.05, .35, .5, (.85, .85, .82)), (-3.8, 1.62, .5, .3, (.5, .65, .8)), (-3.2, 1.1, .45, .65, (.85, .6, .55)))]
    p = V(-5.7, 0, -1.2); [m.cyl((p.x + e, -.3, p.z), (p.x + e * .6, 8.4, p.z), .045, .035, 6, 'METAL', (.45, .25, .18)) for e in (-.25, .25)]; [m.cyl((p.x - .24 + k * .004, .5 + k * .4, p.z), (p.x + .24 - k * .004, .5 + k * .4, p.z), .014, .014, 4, 'METAL', (.45, .25, .18), 0, False) for k in range(19)]; m.cyl((p.x, 8.4, p.z), (p.x, 8.95, p.z), .75, .04, 8, 'METAL', (.28, .32, .30)); m.cyl((p.x, 7.55, p.z + .28), (p.x, 8.0, p.z + .28), .20, .13, 10, 'METAL', (.36, .32, .20))
    niwaki(m, 5.7, -1.0, 2.6, 0, 8); leaves(m, (-1.6, .3, -1.2), (.7, .42, .5), 40, .14); leaves(m, (.3, .3, -1.3), (.6, .36, .45), 36, .14, (.62, .36, .42)); bike(m, 1.2, -1.2, 1.5, (.1, .1, .1)); F(m, 'r', x1, z1).kit('pipe@.4,3.3 ac@4.6 lpg@7.3 meter@1.4 vent@5.4,2.7', 3.3); F(m, 'l', x0, z1).kit('pipe@8,3.3 ac@4.8 vent@7.3,2.7', 3.3); f.bracket(-6, 3.1)
put('sbhall', hall, 'suburb', 6.3, 5.3, 'garden,small')

def factory(m): # small factory: saw-tooth roof with north lights, loading door, dust pipe
    x0, x1, z0, z1 = -8.4, 8.4, -13.4, -1.2; c = (.46, .54, .52); base(m, x0, x1, z0, z1, .6); body(m, x0, x1, z0, z1, .6, 4.6, 'SIDING', c, 4, fr=(.42, .43, .42), f=[(-5.2, .05 + .57, 4.4, 3.4, 'Gv'), (0, 2.6, 3.4, 1.1, 'g'), (4.0, .62, .9, 2.0, 'Dw'), (6.4, 1.4, 2.4, 1.2, 'g')], l=[(3, 1.6, 2.4, 1.2, 'g'), (8.5, 1.6, 2.4, 1.2, 'g')], r=[(3, 1.6, 2.4, 1.2, 'g'), (8.5, .62, 3, 3, 'Gv')], b=[(-4, 1.6, 2.4, 1.2, 'g'), (3, 1.6, 2.4, 1.2, 'g')]); n = 4; W = 16.8 / n; T = 2.0
    for k in range(n):
        a, b = x0 + W * k, x0 + W * (k + 1); m.w = 4; m.poly([(a, 4.6 + T, z1 + .15), (b + .0, 4.62, z1 + .15), (b + .0, 4.62, z0 - .15), (a, 4.6 + T, z0 - .15)], 'RUST' if k == 2 else 'METAL', (.40, .30, .24) if k == 2 else (.34, .40, .40), 0)
        for z, s in ((z1, 1), (z0, -1)): p = [(a, 4.58, z), (b, 4.58, z), (a, 4.6 + T - .03, z)]; m.poly(p if s > 0 else [p[1], p[0], p[2]], 'SIDING', c, 4, [(v[0], v[1]) for v in (p if s > 0 else [p[1], p[0], p[2]])])
        l = F(m, 'l', a); l.quad(z0, z1, 4.58, 4.6 + T, 0, 'SIDING', c, 4, 2); [l.win(z0 + 1.55 + 3.03 * q, 5.15, 2.8, 1.1, 'n', rec=-.03) for q in range(4)]; m.w = 1
        if not m.lod: [m.mesh([(a, 4.6 + T, z - .02), (a, 4.65 + T, z), (a, 4.6 + T, z + .02), (b, 4.62, z - .02), (b, 4.66, z), (b, 4.62, z + .02)], [(0, 1, 4, 3), (1, 2, 5, 4)], 'METAL', (.30, .36, .36)) for z in [z0 + .2 + q * .74 for q in range(17)]]
    f = F(m, 'f', z1); f.canopy(-7.6, -2.8, 4.15, 1.2, .10, (.35, .4, .4)); f.box(1.6, 5.6, 4.0, 4.55, .02, .08, 'METAL', (.84, .83, .78)); write(f, 'YAMATE SEIKI', 3.6, 4.1, .30, .10, (.08, .15, .35)); m.poly([(-7.4, .0, -.0), (-3.0, .0, -.0), (-3.0, .62, z1), (-7.4, .62, z1)], 'CONCRETE', CON); [m.poly([(x, 0, 0), (x, .62, z1), (x, -.4, z1)], 'CONCRETE', CON) for x in (-7.4, -3.0)]; step(m, 3.4, 4.6, .8, (.2, .4, .6), z1); f.lamp(4.7, 2.7, COOL, real=(9, 10, 11), rad=9); f.box(-5.7, -4.7, 4.05, 4.13, .3, .5, 'EMISSIVE', (1, .85, .6), 50); m.lights.append((-5.2, 3.9, -.6, 20, 15, 8, 13, .4))
    m.cyl((7.6, 0, -.55), (7.6, 1.5, -.55), .10, .5, 10, 'GALV'); m.cyl((7.6, 1.5, -.55), (7.6, 3.6, -.55), .5, .5, 14, 'GALV'); m.cyl((7.6, 3.6, -.55), (7.6, 4.0, -.55), .5, .16, 14, 'GALV'); m.tube([V(7.6, 4.0, -.55), V(7.6, 5.0, -.55), V(7.3, 5.0, -1.4)], .13, 8, 'GALV'); [m.bx(7.6 + e - .03, 7.6 + e + .03, 0, 1.6, -.58 + g, -.52 + g, 'METAL', (.4, .42, .42)) for e in (-.4, .4) for g in (-.35, .35)]
    r = dice(8); [m.box((.4 + (k % 3) * .95, .10 + .17 * (k // 3), -.55), (.46, .06, .45), 'WOOD', (.50, .38, .26), 0, r.uniform(-.06, .06)) for k in range(9)]; [m.cyl((-2.2 + k * .62, 0, -.6), (-2.2 + k * .62, .9, -.6), .29, .29, 12, 'METAL', q) for k, q in enumerate(((.10, .25, .45), (.10, .25, .45), (.5, .12, .06)))]; F(m, 'r', x1, z1).kit('pipe@.4,4.5 meter@1 ac@5.4 lpg@11 vent@5.2,3.4', 4.5); F(m, 'l', x0, z1).kit('ac@5.6 pipe@11.6,4.5 ac@6.6', 4.5); f.bracket(8, 4.4)
put('sbfactory', factory, 'suburb', 8.5, 6.8, 'shop', 'mid')

def coin(m): # coin laundry: all glass, drums behind it, yellow band, open all night
    x0, x1, z0, z1 = -5.0, 5.0, -7.6, -.9; ye = (.86, .62, .06); c = (.86, .87, .86); base(m, x0, x1, z0, z1, .15); body(m, x0, x1, z0, z1, .15, 3.7, 'SIDING', c, 0, fr=(.72, .73, .74), l=[(3.5, 1.9, 1.7, .7)], r=[(4.4, 1.9, 1.7, .7)], b=[(0, .2, .9, 2, 'D')], sides='blr'); f = F(m, 'f', z1)
    if m.lod == 2: f.quad(x0, x1, -2.5, 4.4, 0, 'METAL', ye); f.quad(x0 + .2, x1 - .2, .3, 2.85, .05, 'EMISSIVE', (.86, .93, 1), 14)
    else: # a real room behind the glass front
        f.wall(x0, x0 + .25, .15, 3.7, 'SIDING', c, 0); f.wall(x1 - .25, x1, .15, 3.7, 'SIDING', c, 0); f.quad(x0 + .25, x1 - .25, 2.9, 3.7, 0, 'SIDING', c, 0); m.poly([(x0, .17, -3.4), (x1, .17, -3.4), (x1, .17, z1), (x0, .17, z1)], 'METAL', (.62, .60, .56)); m.poly([(x0, 2.9, z1), (x1, 2.9, z1), (x1, 2.9, -3.4), (x0, 2.9, -3.4)], 'METAL', (.85, .86, .86), 14); b = F(m, 'f', -3.4); b.quad(x0, x1, .15, 2.9, 0, 'METAL', (.84, .85, .84), 14); [F(m, q, p).quad(*e, .15, 2.9, 0, 'METAL', (.84, .85, .80), 10) for q, p, e in (('r', x0 + .05, (-z1, 3.4)), ('l', x1 - .05, (-3.4, z1)))]
        for k in range(6):
            a = -4.05 + k * 1.62; [b.box(a - .55, a + .55, y, y + 1.12, 0, .55, 'METAL', (.74, .76, .77), 8, 'bd') for y in (.2, 1.4)]
            for y in (.68, 1.9): b.cyl((a, y, .55), (a, y, .60), .36, .34, 12, 'GALV'); b.cyl((a, y, .60), (a, y, .615), .27, .27, 12, 'GLASS'); b.quad(a - .45, a + .45, y + .42, y + .52, .565, 'EMISSIVE', [(.2, .6, 1), (1, .5, .2)][y > 1], 12)
        m.bx(-1.6, 1.6, .55, .62, -2.1, -1.5, 'METAL', (.82, .80, .74)); [m.bx(x - .04, x + .04, .15, .55, -1.85, -1.75, 'METAL', (.4, .4, .4)) for x in (-1.4, 1.4)]; [m.box((x, .45, -1.35), (.2, .02, .2), 'METAL', ye) for x in (2.6, 3.2, -2.7)]; [m.bx(x - .7, x + .7, 2.86, 2.885, -2.4, -2.25, 'EMISSIVE', COOL, 60) for x in (-3, 0, 3)]
        for a in (-4.75, -3.0, -1.1, 1.1, 3.0, 4.75): f.box(a - .03, a + .03, .15, 2.9, -.08, .02, 'METAL', (.72, .73, .74))
        f.box(x0 + .25, x1 - .25, 2.35, 2.40, -.08, .02, 'METAL', (.72, .73, .74)); f.box(-4.75, -1.1, .15, .5, -.06, .0, 'METAL', (.72, .73, .74)); f.box(1.1, 4.75, .15, .5, -.06, .0, 'METAL', (.72, .73, .74))
    m.bx(x0 - .1, x1 + .1, 3.05, 4.5, z1 - .2, z1 + .25, 'METAL', ye, 12, ''); write(f, 'COIN LAUNDRY', 0, 3.42, .70, .27, (.05, .10, .28), bold=.2); f.led(x0 - .1, x1 + .1, 3.0, .24, COOL, 40, .05); flat(m, x0, x1, z0, z1 - .2, 3.7, .3, .1, 'METAL', (.75, .76, .76)); m.lights += [(-2.6, 2.6, -.3, 17, 19, 21, 13, .6), (2.6, 2.6, -.3, 17, 19, 21, 13, .6)]; [m.bx(x - .5, x + .5, 3.8, 4.7, -6, -5.2, 'METAL', (.7, .71, .7)) for x in (-3, 2)]; [m.cyl((x, 3.7, -6.8), (x, 5.2, -6.8), .16, .16, 9, 'GALV') for x in (-3.6, -2.2, -.8, .6, 2.0, 3.4)]; bike(m, -4.1, -.25, 1.5); m.box((4.6, .5, -.4), (.26, .48, .02), 'METAL', ye, 0, -.15); F(m, 'r', x1, z1).kit('pipe@.3,3.6 lpg@5.4 meter@2.6 vent@2,2.8', 3.5); F(m, 'l', x0, z1).kit('pipe@.3,3.6 ac@2 ac@5.4 gas@6.1', 3.5)
put('sbcoin', coin, 'suburb', 5.1, 3.9, 'shop,small')

def greenhouse(m): # two arched tunnels of milky film side by side, one with rolled-up sides
    lot(m, -6.2, 6.2, -17, 0, .04, 'grass')
    for k, (cx, up) in enumerate(((-3.1, 0), (3.1, 1))):
        R_, H_ = 2.75, 2.9; n = 12 if not m.lod else 8 if m.lod == 1 else 6; z0, z1 = -16.6, -.4; A_ = [pi * q / n for q in range(n + 1)]; P = [(cx - math.cos(a) * R_, .06 + math.sin(a) ** .72 * H_) for a in A_]; film = (.70, .76, .73); m.w = 4
        for i, ((x, y), (u, v)) in enumerate(zip(P, P[1:])):
            if up and i in (0, n - 1): continue
            m.poly([(x, y, z0), (x, y, z1), (u, v, z1), (u, v, z0)], 'METAL', film if i % 2 else (.67, .73, .70), 3, None, True)
        for z, s in ((z1, 1), (z0, -1)): p = [(x, y, z) for x, y in P]; m.poly(p[::-1] if s > 0 else p, 'METAL', film, 3)
        m.w = 1
        if m.lod < 2:
            for q in range(0, 17, 1 if not m.lod else 4): z = z0 + (z1 - z0) * q / 16; [m.cyl((cx + (x - cx) * 1.008, y * 1.008, z), (cx + (u - cx) * 1.008, v * 1.008, z), .016, .016, 3, 'GALV', WHITE, 0, False) for (x, y), (u, v) in zip(P, P[1:])]
            f = F(m, 'f', z1); f.box(cx - .75, cx + .75, .06, 2.05, .02, .06, 'METAL', (.60, .66, .63)); [f.box(cx + e - .02, cx + e + .02, .06, 2.05, .06, .09, 'GALV') for e in (-.75, -.02, .02, .75)]; [f.box(cx - .75, cx + .75, y, y + .04, .06, .09, 'GALV') for y in (.06, 1.0, 2.01)]
        if up: # rows of plants seen through the open side
            [m.bx(cx + e - .35, cx + e + .35, .0, .22, z0 + .6, z1 - 1, 'WOOD', (.30, .22, .16), 0, 'd') for e in (-1.7, 0, 1.7)]; [leaves(m, (cx + e, .62, z), (.34, .45, .85), 34, .16, (.42, .58, .26), 3 + int(z)) for e in (-1.7, 1.7) for z in ((-14.6, -12.4, -10.2, -8.0, -5.8, -3.6) if not m.lod else (-12, -6))]; [m.cyl((cx + s * 2.72, .95, z0 + .1), (cx + s * 2.72, .95, z1 - .1), .07, .07, 6, 'METAL', film) for s in (1, -1)]
    crates(m, -.2, -1.2, 4, (.10, .35, .20)); crates(m, .3, -1.1, 3, (.12, .25, .5)); m.cyl((0, 0, -3), (0, 1.15, -3), .55, .55, 14, 'METAL', (.75, .68, .28)); m.tube([V(0, .3, -2.4), V(-.05, .08, -1.8), V(.1, .07, -.6)], .02, 5, 'METAL', (.08, .3, .35)); m.box((-.05, .5, -5), (.35, .45, .6), 'METAL', (.42, .44, .42)); m.lights.append((-3.1, 1.6, .6, 5, 4.5, 3, 7, .3)); F(m, 'f', -.4).box(-3.3, -2.9, 2.35, 2.45, .02, .1, 'EMISSIVE', WARM, 30)
put('sbgreenhouse', greenhouse, 'suburb', 6.2, 8.5, 'garden', h=3.0, boxes=[(-3.1, -8.5, 2.7, 8.1, -1, 2.6), (3.1, -8.5, 2.7, 8.1, -1, 2.6)])

def koban(m): # police box: tiled corner, glass front, red lamp, posters
    x0, x1, z0, z1 = -2.9, 2.9, -5.4, -.6; c = (.70, .68, .63); base(m, x0, x1, z0, z1, .15); body(m, x0, x1, z0, z1, .15, 3.3, 'SIDING', c, 5, fr=ALU, f=[(-.6, .2, 2.7, 2.3, 'S')], r=[(1.5, .9, 1.7, 1.5, 'S')], l=[(3, 1.2, 1.2, 1, 'g')], b=[(0, 1.4, .8, .8, 'g')]); body(m, x0, x1 - 1.6, z0, z1 - 1.2, 3.3, 5.6, 'SIDING', (.86, .85, .82), 6, fr=ALU, f=[(-1.6, 3.9, 1.2, 1.1), (.2, 3.9, 1.2, 1.1)], l=[(2, 4, 1.2, 1)], r=[(2, 4, .8, 1)], b=[(-1, 4.2, 1.2, .8)])
    flat(m, x0, x1 - 1.6, z0, z1 - 1.2, 5.6, .3, .1, 'SIDING', (.86, .85, .82), 6); m.w = 3; m.bx(x0 - .15, x1 + .15, 3.3, 3.42, z0 - .1, z1 + .9, 'METAL', (.30, .32, .34), 0, ''); m.w = 1; f = F(m, 'f', z1); [m.bx(x - .1, x + .1, 0, 3.3, z1 + .62, z1 + .82, 'SIDING', c, 5) for x in (x1 - .1,)]; f.box(-2.3, 1.1, 2.72, 3.22, .02, .12, 'METAL', (.88, .88, .86), 20); write(f, 'KOBAN', .25, 2.81, .30, .145, (.06, .10, .32)); write(f, '交番', -1.45, 2.79, .36, .145, (.06, .10, .32))
    m.cyl((x1 - .1, 3.42, z1 + .72), (x1 - .1, 3.58, z1 + .72), .07, .07, 8, 'METAL', DARK); m.cyl((x1 - .1, 3.58, z1 + .72), (x1 - .1, 3.86, z1 + .72), .15, .13, 12, 'EMISSIVE', (1, .05, .03), 60); m.lights += [(-.6, 2.7, .5, 14, 15, 16, 11, .4), (x1 - .1, 3.72, .9, 16, .9, .5, 10, .2)]; m.bx(-1.1, -.1, 3.27, 3.295, .0, .15, 'EMISSIVE', COOL, 60); f.box(1.3, 2.6, .95, 2.0, .02, .06, 'METAL', (.30, .33, .32)); r = dice(4); [f.quad(1.36 + .41 * (k % 3), 1.72 + .41 * (k % 3), 1.0 + .5 * (k // 3), 1.44 + .5 * (k // 3), .078, 'SIDING', [(.85, .85, .82), (.80, .70, .25), (.55, .65, .8), (.85, .55, .5), (.8, .82, .8), (.6, .75, .6)][k], 6) for k in range(6)]; bike(m, 2.0, -.05, 1.5, (.80, .80, .80)); m.cyl((-2.6, 0, -.25), (-2.6, .8, -.25), .06, .06, 7, 'METAL', (.7, .1, .06));
    g = F(m, 'f', z1 - 1.2); g.cyl((-.7, 5.25, 0), (-.7, 5.25, .05), .20, .20, 10, 'METAL', (.80, .62, .16)); F(m, 'r', x1, z1).kit('ac@3.6 pipe@4.5,3.2 meter@2.8', 3.2); F(m, 'l', x0, z1).kit('ac@1.6 pipe@.4,3.2 vent@4.2,2.6', 3.2); f.bracket(-2.7, 3.0); m.cyl((-2.3, 5.6, -4), (-2.3, 9.0, -4), .035, .02, 6, 'GALV'); pots(m, -2.4, -2.0, -.3, 1)
put('sbkoban', koban, 'suburb', 3.0, 2.75, 'corner,small')

def bungalow(m): # single-storey house of 1967: two shallow gables, veranda, hedge and carport
    lot(m, -7.2, 7.2, -11.4, 0, .07, 'grass'); c = (.86, .84, .76); a = (-6.6, 2.4, -10.8, -4.2); b = (-2.2, 2.4, -10.8, -2.6); base(m, *a); base(m, *b); body(m, *a, .42, 3.05, 'SIDING', c, 0, fr=ALU, f=[(-4.4, .5, 3.4, 1.9, 's')], l=[(2, 1.2, 1.2, 1.1, 's'), (5, 1.4, .7, .7, 'g')], b=[(-4, 1.2, 1.7, 1, 's'), (0, 1.3, .7, .7, 'g')], r=[(3.4, 1.3, .7, .7, 'g'), (5.4, .5, .8, 2, 'D')]); body(m, *b, .42, 3.05, 'SIDING', c, 0, fr=ALU, f=[(-1.0, .45, 1.6, 2.0, 'T'), (1.3, 1.1, 1.2, 1.1, 'g')], r=[(1, 1.2, 1.2, 1, 's')], sides='flr')
    roof(m, *a, 3.05, 1.35, .7, 'tile', REDTILE, 'gable', infill=('SIDING', c, 0)); roof(m, b[0], b[1], -7.5, b[3], 3.05, .95, .6, 'tile', REDTILE, 'gable', 'z', infill=('SIDING', c, 0)); m.bx(-6.4, -2.4, .32, .40, -4.2, -3.4, 'WOOD', (.46, .34, .22)); hedge(m, -7.1, -.8, -.65, -.12, .0, 1.35, n=360 if not m.lod else 0); hedge(m, -7.15, -6.75, -11, -.7, 0, 1.35, n=160 if not m.lod else 0) if m.lod < 2 else None
    g = (.48, .46, .42); [m.cyl((x, 0, z), (x, 2.3, z), .05, .05, 7, 'METAL', g) for x in (3.2, 6.7) for z in (-.8, -5.4)]; m.w = 2; m.poly([(2.9, 2.42, -5.8), (2.9, 2.42, -.4), (7.0, 2.28, -.4), (7.0, 2.28, -5.8)], 'METAL', (.46, .52, .52)); m.w = 1; [m.bx(2.9, 7.0, 2.2, 2.28, z - .04, z + .04, 'METAL', g) for z in (-.8, -3.1, -5.4)]; m.poly([(3.0, .085, -5.8), (6.9, .085, -5.8), (6.9, .085, 0), (3.0, .085, 0)][::-1], 'CONCRETE', CON); [m.bx(x - .2, x + .2, .07, .10, z - .2, z + .2, 'CONCRETE', (.55, .55, .52)) for x, z in ((-.2, -.5), (-.35, -1.1), (-.5, -1.7), (-.8, -2.2))]
    f = F(m, 'f', b[3]); f.lamp(.05, 2.1); m.bx(-.75, -.45, -2.5, 1.45, -.42, -.12, 'CONCRETE', CON); m.bx(.35, .65, -2.5, 1.45, -.42, -.12, 'CONCRETE', CON); mailbox(m, .5, -.03, 1.15); niwaki(m, -5.4, -1.9, 2.5, .07, 4); tree(m, -3.3, -1.7, 2.9, .95, .07, (.62, .30, .20), 200, 3); leaves(m, (1.4, .4, -1.2), (.55, .45, .5), 50, .14, (.60, .40, .48)); pots(m, 1.0, 2.6, -2.2, 4, .07, 8); F(m, 'r', 2.4, -2.6).kit('ac@2.4 pipe@.3,2.9 meter@3.2 lpg@7.4 vent@4,2.6', 2.9); F(m, 'l', -6.6, -4.2).kit('ac@3.5 pipe@6.2,2.9', 2.9); f.bracket(2.1, 2.75); antenna(m, -3, 4.2, -7.5, 2.6); bike(m, 6.3, -4.6, .1, (.15, .3, .25), .09); F(m, 'f', -4.2).washing(-6.3, -3.2, 2.2, 1.5, .8)
put('sbbungalow', bungalow, 'suburb', 7.2, 5.7, 'garden', boxes=[(-2.1, -7.5, 4.5, 3.3, -2.5, 4.4), (.1, -3.4, 2.3, .8, -2.5, 4), (-4, -.4, 3.1, .3, -1, 1.3), (.5, -.27, .15, .15, -1, 1.45)])

def nagaya(m): # wooden row of three little homes with lattices, blinds and a crowd of flower pots
    n = 3; W = 4.0; x0, x1, z0, z1 = -6.0, 6.0, -7.4, -.9; base(m, x0, x1, z0, z1, .3); wd = [(.36, .27, .20), (.62, .57, .48), (.42, .30, .21)]
    for k in range(n):
        a, b = x0 + W * k, x0 + W * (k + 1); mt = ('SIDING', wd[k], 6 if k == 1 else 2); body(m, a, b, z0, z1, .3, 2.75, *mt, fr=OLDWOOD if k != 2 else ALU, f=[(a + 1.0, .35, 1.6, 1.95, 'T'), (a + 2.95, .95, 1.6, 1.2, 'gb' if k else 'g')], b=[(a + 2, 1.1, 1.6, 1.1, 'g')], sides='fb' + ('l' if k == 0 else '') + ('r' if k == 2 else ''), l=[(3, 1.2, 1.2, 1, 'g')], r=[(3, 1.2, 1.2, 1, 's')]); body(m, a, b, z0, z1 - .7, 2.75, 4.95, *mt, fr=OLDWOOD if k != 1 else ALU, f=[(a + 2, 3.45, 2.8, 1.2, 'r' if k != 1 else 'rb')], b=[(a + 2, 3.5, 1.7, 1.1)], sides='fb' + ('l' if k == 0 else '') + ('r' if k == 2 else ''), l=[(3, 3.5, 1.2, 1, 'h')], r=[(3, 3.5, 1.2, 1, 'h')])
        f = F(m, 'f', z1); f.lamp(a + 1.98, 2.0, real=(9, 5.5, 2.6) if k != 1 else None, rad=8); mailbox(m, a + 1.98, z1 + .1, 1.2, [(.55, .06, .04), (.2, .2, .2), (.7, .68, .62)][k]); f.gas(a + 3.85 if k < 2 else a + 2.05 + 1.78); pots(m, a + 2.2, a + 3.7, z1 + .32, 5 - k, 0, 50 + k); f.pipe(a + .08, 2.6); f.meter(a + .1 + .12, 1.75, 2.6) if k else None
    shed(m, x0 - .35, x1 + .35, z1 - .72, z1 + .75, 3.2, 2.62, (.21, .21, .21), 'tile'); roof(m, x0, x1, z0, z1 - .7, 4.95, 1.6, .6, 'tile', (.21, .21, .21), 'gable', infill=('SIDING', wd[0], 2)); g = F(m, 'f', z1 - .7); g.washing(-5.7, -2.4, 4.72, .5, .8); g.futon(.7, 3.95, .19, 1.0, (.62, .30, .32)); bike(m, -5.6, -.15, 1.5, (.1, .1, .1)); bike(m, 1.2, .0, 1.7, (.35, .10, .08)); crates(m, 5.75, -.55, 2); m.cyl((-2.2, 0, -.5), (-2.2, .45, -.5), .18, .24, 10, 'METAL', (.15, .30, .55)); F(m, 'l', x0, z1).kit('ac@4.6 vent@5,2.4 pipe@6.2 lpg@1.6', 4.8); F(m, 'r', x1, z1).kit('ac@4.6 meter@1.2 vent@5.2,2.4 heater@5.8 pipe@.3,2.6', 4.8); g.bracket(5.8, 4.6); g.bracket(-1.9, 4.6); antenna(m, -1, 6.1, -4.4, 2); antenna(m, 4.5, 6.1, -4.6, 1.7)
put('sbnagaya', nagaya, 'suburb', 6.05, 3.75, 'small')
# ============================================================ B) houses by architects
CONCR, OFFW, BLACK, SLAT = (.62, .64, .67), (.93, .92, .90), (.045, .045, .05), (.28, .19, .13)
def panels(f, a0, a1, y0, y1, w=1.8, h=.9): # joints and tie holes of exposed concrete
    if f.m.lod: return
    nx, ny = max(1, round((a1 - a0) / w)), max(1, round((y1 - y0) / h)); dx, dy = (a1 - a0) / nx, (y1 - y0) / ny; dk = (.27, .27, .265)
    for i in range(1, nx): f.quad(a0 + dx * i - .006, a0 + dx * i + .006, y0, y1, .016, 'CONCRETE', dk)
    for j in range(1, ny): f.quad(a0, a1, y0 + dy * j - .006, y0 + dy * j + .006, .017, 'CONCRETE', dk)
    for i in range(nx):
        for j in range(ny): [f.quad(a0 + dx * (i + u) - .018, a0 + dx * (i + u) + .018, y0 + dy * (j + .5) - .018, y0 + dy * (j + .5) + .018, .016, 'METAL', (.13, .13, .13)) for u in (.25, .75)]
def slats(f, a0, a1, y0, y1, d=.10, pitch=.14, w=.045, col=SLAT, mat='WOOD', level=False, back=True): # screen of upright (or level) battens
    m = f.m
    if m.lod == 2: f.quad(a0, a1, y0, y1, d, 'SIDING' if mat == 'WOOD' else 'METAL', col, 2 if mat == 'WOOD' else 0, 2); return
    L = (y1 - y0) if level else (a1 - a0); k = 1 if not m.lod else 3; n = max(2, round(L / (pitch * k))); m.w = 2
    for i in range(n + 1):
        q = L * i / n; p, r = (a0, a1) if level else (a0 + q - w / 2 * k, a0 + q + w / 2 * k); u, v = (y0 + q - w / 2 * k, y0 + q + w / 2 * k) if level else (y0, y1); f.box(p, r, u, v, d - .06, d, mat, col, 0, 'b' + ('lr' if level else 'ud') if not m.lod else 'blrud')
    m.w = 1
def drive(m, x0, x1, z0, z1, y=.075): # paved drive between strips of grass
    n = 4 if m.lod < 2 else 1
    for k in range(n): m.poly([(x0, y, z1 - (z1 - z0) * k / n - .05), (x1, y, z1 - (z1 - z0) * k / n - .05), (x1, y, z1 - (z1 - z0) * (k + 1) / n + .05), (x0, y, z1 - (z1 - z0) * (k + 1) / n + .05)], 'CONCRETE', (.52, .52, .51))
def pane(f, a0, a1, y0, y1, d=0, n=None, fr=BLACK, slab=.05): # wall of glass with thin posts
    m = f.m; n = n or max(1, round((a1 - a0) / 2.4)); w = (a1 - a0) / n; m.w = 3
    for k in range(n): ww, hh = round(w, 1), round(y1 - y0, 1); f.quad(a0 + w * k, a0 + w * (k + 1), y0, y1, d, 'HOUSEWIN', WHITE, housewin(min(ww, 6.3), min(hh, 6.3), int(abs(a0 * 7 + k * 5 + y0 * 11 + f.pos * 3)) & 63), [(0, 0), (ww, 0), (ww, hh), (0, hh)])
    m.w = 1
    if m.lod < 2: [f.box(a0 + w * k - .025, a0 + w * k + .025, y0, y1, d, d + .07, 'METAL', fr, 0, 'bud') for k in range(n + 1)]; [f.box(a0, a1, y - .025, y + .025, d, d + .075, 'METAL', fr, 0, 'blr') for y in (y0 + .025, y1 - .025)]
def block(m, x0, x1, z0, z1, y0, y1, mat='SIDING', col=OFFW, par=3, top='ROOF', under=None, **k): # a volume with roof edge and, when it hangs free, an underside
    body(m, x0, x1, z0, z1, y0, y1, mat, col, par, **k)
    if top: flat(m, x0, x1, z0, z1, y1 - .02, .22, .10, mat if mat != 'STONE' else 'CONCRETE', col, par if mat != 'STONE' else 0, (.12, .12, .12) if col == BLACK or sum(col) < 1 else (.72, .72, .70))
    if under: m.w = 2; m.poly([(x0, y0 + .001, z0), (x1, y0 + .001, z0), (x1, y0 + .001, z1), (x0, y0 + .001, z1)], *under); m.w = 1
def spots(m, pts, y, real=(13, 8.5, 4.2), rad=10): # downlights in a soffit
    for i, (x, z) in enumerate(pts): m.bx(x - .07, x + .07, y - .012, y - .001, z - .07, z + .07, 'EMISSIVE', WARM, 90, 'u'); i % 2 == 0 and m.lights.append((x, y - .15, z, *real, rad, .25))
def number(f, a, y, s='7', col=(.85, .85, .83)): write(f, s, a, y, .22, .03, col, 'METAL', 0)
def gatepost(m, x, z, h=1.5, col=CONCR, mat='CONCRETE', num='12'): m.bx(x - .45, x + .45, -2.5, h, z - .10, z + .10, mat, col, 0, 'd'); f = F(m, 'f', z + .10); f.box(x - .16, x + .22, h - .55, h - .40, -.0, .03, 'METAL', BLACK); f.box(x + .28, x + .38, h - .62, h - .36, 0, .03, 'METAL', (.6, .6, .6)); number(f, x - .28, h - .32, num, BLACK); f.box(x - .4, x + .4, h - .02, h + .01, .0, .04, 'EMISSIVE', WARM, 40)

def cubes(m): # white boxes shifted against each other, dark reveal between them
    lot(m, -5.6, 5.6, -12, 0, .06, 'gravel'); block(m, -5.2, 1.4, -11.4, -2.8, .06, 3.2, fr=BLACK, f=[(-4.45, .1, 1.0, 2.4, 'Dk'), (-1.4, .15, 4.2, 2.6, '')], l=[(3, 1.9, 1.7, .5), (6, .5, .5, 2)], b=[(-3, .2, 2.4, 2.2)]); block(m, 1.4, 5.2, -11.4, -5.4, .06, 3.2, col=(.32, .32, .33), par=6, f=[(3.3, .1, 3.2, 2.4, 'Gk')], r=[(3, 1.9, 1.7, .5)], b=[(3, 1.2, 1.7, 1)], sides='fbr', top=None)
    block(m, -2.6, 5.4, -10.6, -2.2, 3.2, 6.3, under=('SIDING', (.42, .29, .20), 2), fr=BLACK, f=[(.2, 3.7, 3.2, 2.0, ''), (4.2, 3.6, .5, 2.4)], r=[(2.2, 5.1, 2.4, .6), (6, 3.9, 1.2, 1.4)], l=[(3, 3.9, 1.2, 1.5)], b=[(0, 4, 1.7, 1.2), (3, 4, 1.7, 1.2)]); block(m, -4.9, -.4, -10.9, -6.6, 5.6, 8.2, col=(.93, .92, .90), f=[(-2.7, 5.9, 2.6, 1.7, '')], l=[(2, 6.3, 1.2, 1)], b=[(-2.6, 6.3, 1.7, 1)]); block(m, -4.6, -2.6, -10.4, -6.7, 3.2, 5.62, col=(.32, .32, .33), par=6, top=None, sides='fl')
    f = F(m, 'f', -2.8); [m.lod < 2 and s.box(a0, a1, 3.22, 3.26, -.02, .02, 'METAL', BLACK) for s, a0, a1 in ((f, -5.2, -2.6),)]; F(m, 'f', -3.2 + .0).box(-5.1, -2.65, 3.4, 4.25, -.0, .03, 'METAL', (.42, .50, .50), 0, '') ; spots(m, ((2.4, -4.0), (3.8, -4.0), (4.6, -2.9)), 3.2); f.led(-4.95, -3.95, 2.66, .03); drive(m, 1.7, 5.0, -5.4, -.05); gatepost(m, -2.6, -.3, 1.5, OFFW, 'CONCRETE', '3'); m.bx(-5.5, -3.1, -2.5, 1.1, -.36, -.24, 'SIDING', OFFW, 3, 'd'); tree(m, -4.4, -1.5, 4.2, 1.0, .06, (.44, .56, .30), 240, 2); [leaves(m, (x, .22, -.9), (.28, .28, .26), 22, .12, (.46, .52, .34)) for x in (-3.4, -2.4, -1.5)]; [m.bx(-1.6 + k * .1 - .5, -.6 + k * .1 - .5, .05, .11, z - .25, z + .25, 'CONCRETE', (.62, .62, .60)) for k, z in enumerate((-.4, -1.1, -1.8, -2.45))]; F(m, 'l', -5.2, -2.8).kit('ac@5 vent@7.6,2.7 meter@8'); F(m, 'r', 5.2, -5.4).kit('ac@4.6 gas@5.5'); m.lights.append((-4.4, 2.2, -2.2, 10, 6.5, 3, 8, .3))
put('sbmcubes', cubes, 'modern', 5.6, 6, 'villa,small', boxes=[(-1.9, -7.1, 3.3, 4.3, -2.5, 6.3), (3.4, -8.4, 1.9, 3, -2.5, 6.3), (3.4, -3.8, 2, 1.6, 3.2, 6.3), (-3.8, -.3, 1.7, .12, -2.5, 1.3)])

def slot(m): # exposed concrete with slot windows and a deep cut for the door
    lot(m, -4.6, 4.6, -11.6, 0, .06, 'gravel'); C = ('CONCRETE', CONCR, 0); block(m, -4.4, 1.0, -11.2, -1.0, .06, 7.4, *C, fr=BLACK, f=[(-3.7, 1.0, .3, 5.4, 'n'), (-.9, 5.4, 2.8, .4, 'n'), (-1.3, 1.9, .3, 2.0, 'n')], l=[(2, 5.6, 2.4, .4, 'n'), (6, .8, .3, 4.6, 'n'), (8.4, 4.2, 1.2, 1.2, 'n')], b=[(-2, .3, 2.4, 2.2), (-2, 4, 2.4, 1.6)], r=[(8, 5.4, 1.2, 1.2)]); block(m, 1.0, 4.4, -11.2, -3.4, .06, 5.0, *C, fr=BLACK, f=[(2.7, .1, 2.6, 2.4, 'Gk'), (2.7, 3.3, 2.4, .4, 'n')], r=[(3, 3.2, 2.4, .4, 'n'), (6, 1, 1.2, 1.2)], b=[(2.7, .3, 1.7, 2.2)], sides='fbr')
    f, g, l = F(m, 'f', -1.0), F(m, 'f', -3.4), F(m, 'l', -4.4, -1.0); panels(f, -3.5, 1.0, .06, 1.86); panels(f, -1.1, 1.0, 1.86, 5.4); panels(f, -3.5, -2.4, 1.86, 7.38, 1.1); panels(l, -11.2, -7.3, .06, 3.7); panels(l, -6.8, -1.0, .06, 5.5); panels(g, 1.0, 4.4, 3.8, 5.0, 1.7, .6); panels(F(m, 'r', 4.4, -3.4), 3.4, 11.2, 3.7, 5.0, 1.95, .65)
    r = F(m, 'r', 1.0); r.box(1.5, 2.6, .1, 2.5, -.0, .04, 'WOOD', (.36, .24, .16)); r.box(2.45, 2.48, .9, 1.7, .04, .09, 'GALV'); m.bx(1.0, 4.4, 2.75, 2.93, -3.4, -.9, 'CONCRETE', CONCR); m.bx(4.2, 4.4, -2.5, 2.75, -2.2, -.9, 'CONCRETE', CONCR); spots(m, ((2.0, -1.6), (3.4, -1.6), (2.7, -2.8)), 2.75); r.led(1.0, 3.4, .12, .03); drive(m, 1.3, 4.1, -3.4, 0); hedge(m, -4.3, -.2, -.75, -.35, .06, .6, (.40, .46, .32), 90 if not m.lod else 0); number(f, .5, 1.95, '21'); f.box(.2, .8, 1.35, 1.5, 0, .03, 'METAL', BLACK); l.led(-10.6, -2, .14, .04); m.lights.append((-5.0, .4, -5, 6, 3.8, 1.8, 7, .3)); F(m, 'r', 4.4, -3.4).kit('ac@6.8 meter@1 vent@4.6,2.5'); solar(m, -4.0, .6, -9.8, 7.9, -7.6, 7.5, 5)
    m.lod == 0 and [m.poly([(x, 7.38, -9.8), (x, 7.38, -7.6), (x, 7.52, -7.6), (x, 7.92, -9.8)], 'METAL', BLACK) for x in (-4.0, .6)]
put('sbmslot', slot, 'modern', 4.6, 5.8, 'villa,small', boxes=[(-1.7, -6.1, 2.7, 5.1, -2.5, 7.4), (2.7, -7.3, 1.7, 3.9, -2.5, 5), (2.7, -2.1, 1.7, 1.3, 2.75, 3), (4.3, -1.5, .1, .65, -2.5, 2.75)])

def slatted(m): # upper floor wrapped in dark battens over a glass and stone ground floor
    lot(m, -6.2, 6.2, -12.4, 0, .06, 'paving'); body(m, -5.4, 2.4, -11.6, -3.2, .06, 3.0, 'STONE', (.50, .48, .45), 1, fr=BLACK, l=[(5, .6, .6, 1.8)], r=[(6, 1, 1.2, 1.2)], b=[(-2, .3, 3, 2.2)], sides='blr'); f = F(m, 'f', -3.2); pane(f, -3.6, 2.4, .1, 3.0); f.quad(-5.4, -3.6, .06, 3.0, 0, 'STONE', (.50, .48, .45), 1, 2); f.box(-4.95, -3.95, .08, 2.4, .02, .07, 'WOOD', (.42, .27, .17)); f.box(-4.12, -4.08, .8, 1.7, .07, .12, 'GALV')
    x0, x1, z0, z1 = -5.9, 5.9, -11.9, -1.8; dk = (.20, .15, .12); block(m, x0, x1, z0, z1, 3.0, 6.3, 'SIDING', dk, 2, under=('SIDING', (.46, .32, .21), 2), fr=BLACK, f=[(-3.6, 3.5, 2.6, 2.2, ''), (1.6, 3.5, 4.0, 2.2, '')], l=[(3, 3.7, 1.7, 1.8), (7, 3.9, 1.2, 1.2)], r=[(3, 3.7, 1.7, 1.8), (7, 3.9, 1.2, 1.2)], b=[(-3, 3.8, 2.4, 1.5), (3, 3.8, 2.4, 1.5)]); s = F(m, 'f', z1); slats(s, x0, -.6, 3.02, 6.42, .16, .15, .05, SLAT); slats(s, 3.9, x1, 3.02, 6.42, .16, .15, .05, SLAT); m.lod < 2 and [s.box(-.6, 3.9, y, y + .06, 0, .18, 'METAL', BLACK) for y in (3.02, 6.36)]; slats(F(m, 'r', x1), 1.75, 6.4, 3.02, 6.42, .14, .17, .05, SLAT); slats(F(m, 'l', x0), -6.4, -1.75, 3.02, 6.42, .14, .17, .05, SLAT)
    [m.bx(x - .07, x + .07, .0, 3.0, z - .07, z + .07, 'METAL', BLACK) for x, z in ((5.5, -2.2), (5.5, -10.5))]; m.bx(2.4, 5.8, .05, 3.0, -11.6, -11.4, 'CONCRETE', CONCR); spots(m, ((-4.4, -2.5), (1.0, -2.5), (4.2, -4.0), (4.2, -8.0), (-1.7, -2.5)), 3.0, (15, 9.8, 4.8), 11); s.led(x0 + .1, x1 - .1, 2.96, -.1, WARM, 45, .03); drive(m, 2.8, 5.4, -11.2, -.1); m.bx(-6.0, 1.6, -2.5, .55, -.55, -.15, 'STONE', (.50, .48, .45), 1, 'd'); hedge(m, -5.9, 1.5, -.5, -.2, .5, .95, (.42, .5, .34), 150 if not m.lod else 0); tree(m, -5.0, -1.3, 3.6, .9, .06, (.58, .24, .16), 220, 4); gatepost(m, 2.15, -.4, 1.35, (.2, .2, .2), 'METAL', '5'); F(m, 'l', -5.4, -3.2).kit('ac@3 ac@6.4 vent@4.4,2.6'); F(m, 'r', 2.4, -3.2).kit('gas@4 meter@3.4')
put('sbmslat', slatted, 'modern', 6.2, 6.2, 'villa', boxes=[(-1.5, -7.4, 3.9, 4.2, -2.5, 6.4), (0, -6.8, 5.9, 5, 3, 6.4), (-2.2, -.35, 3.8, .2, -2.5, 1), (5.5, -2.2, .1, .1, 0, 3), (4.1, -11.5, 1.7, .1, 0, 3)])

def blackgable(m): # one sharp gable in black standing-seam metal, gable end all glass
    lot(m, -5.0, 5.0, -14.6, 0, .06, 'gravel'); x0, x1, z0, z1, H1, R1 = -3.4, 3.4, -14.0, -2.6, 4.4, 3.5; bk = (.085, .085, .095); body(m, x0, x1, z0, z1, .06, H1, 'METAL', bk, 0, fr=BLACK, l=[(3, .2, 2.4, 2.3), (7.4, 1.4, .8, 2.2), (10, 3, 1.2, .8)], r=[(2.2, 3.0, 2.4, .7), (6.6, .15, 1.0, 2.3, 'D'), (9.4, .9, 1.7, 1.4)], b=[(0, .2, 3.0, 2.2), (0, 3.4, 1.7, 1.5)], sides='blr')
    for s, x in ((1, x1), (-1, x0)):
        p = [(x, H1, z1 + .8), (x, H1, z0), (0, H1 + R1, z0), (0, H1 + R1, z1 + .8)]; m.w = 5; m.poly(p[::s], 'METAL', bk); m.w = 1
        if m.lod == 0:
            W_ = F(m, 'r' if s > 0 else 'l', x); u = V(3.4 * s, -R1, 0).normalized()
            for k in range(27): z = z0 + .02 + (z1 + .78 - z0) * k / 26; m.mesh([(x, H1, z - .014), (x + s * .03, H1 + .03, z), (x, H1, z + .014), (0, H1 + R1, z - .014), (0, H1 + R1 + .04, z), (0, H1 + R1, z + .014)], [(0, 1, 4, 3), (1, 2, 5, 4)], 'METAL', bk)
            for k in range(25):
                z = z0 + .02 + (z1 - z0) * k / 25; t = z1 - z
                if any(abs(t - q) < w for q, w in (((3, 1.35), (7.4, .55), (10, .75)) if s < 0 else ((2.2, 1.35), (6.6, .65), (9.4, 1.0)))): continue
                a = z if s < 0 else -z; W_.box(a - .012, a + .012, .1, H1, 0, .03, 'METAL', bk, 0, 'bud')
        m.bx(min(x, x - s * .16), max(x, x - s * .16), .0, H1 - .0, z1, z1 + .8, 'METAL', bk); m.poly([(x - s * .16, H1 - .02, z1 + .8), (0, H1 + R1 - .18, z1 + .8), (0, H1 + R1, z1 + .8), (x, H1, z1 + .8)][::s], 'METAL', bk); m.poly([(x - s * .16, H1 - .03, z1 + .8), (x - s * .16, H1 - .03, z1), (0, H1 + R1 - .18, z1), (0, H1 + R1 - .18, z1 + .8)][::s], 'WOOD', (.46, .31, .20))
    p = [(x1, H1, z0), (x0, H1, z0), (0, H1 + R1, z0)]; m.w = 3; m.poly(p, 'METAL', bk); f = F(m, 'f', z1); pane(f, x0 + .16, x1 - .16, .1, 3.0, 0, 3); f.box(x0 + .16, x1 - .16, 3.0, 3.24, 0, .10, 'METAL', bk); q = [(x0 + .16, 3.24), (x1 - .16, 3.24), (x1 - .16, 4.38), (0, 7.7), (x0 + .16, 4.38)]; m.w = 5; m.poly([(x, y, z1 + .01) for x, y in q], 'HOUSEWIN', WHITE, housewin(6.3, 4.4, 9), [(x - x0 - .16, y - 3.24) for x, y in q]); m.w = 1
    if m.lod < 2: [f.box(x - .03, x + .03, 3.24, 7.7 - abs(x) * 1.03, .01, .08, 'METAL', BLACK) for x in (-1.1, 1.1)]
    F(m, 'r', x1, z1).canopy(z1 * -1 + 5.8, -z1 + 7.5, 2.55, 1.0, .06, BLACK); F(m, 'r', x1, z1).lamp(-z1 + 7.4, 1.9); m.bx(x1 + .05, x1 + 1.4, .05, .14, z1 - 7.4, z1 - 5.8, 'CONCRETE', CONCR); m.bx(-3.0, 3.0, .04, .22, z1 + .8, z1 + 2.0, 'WOOD', (.50, .36, .24)); f.led(x0 + .2, x1 - .2, 2.94, .11); m.cyl((-1.7, 6.2, -10), (-1.7, 8.4, -10), .16, .16, 10, 'METAL', BLACK); m.cyl((-1.7, 8.4, -10), (-1.7, 8.5, -10), .24, .24, 10, 'METAL', BLACK); tree(m, -4.2, -1.2, 5.2, .8, .06, (.44, .58, .30), 260, 8); drive(m, 3.55, 4.95, -8, 0); hedge(m, -4.9, 1.8, -.45, -.12, .05, .8, (.40, .5, .32), 130 if not m.lod else 0); gatepost(m, 2.7, -.3, 1.3, (.1, .1, .1), 'METAL', '8'); F(m, 'l', x0, z1).kit('ac@5.4 vent@9,2.4 meter@8.6 heater@10.4'); m.lights += [(0, 2.8, -1.9, 17, 11, 5.4, 12, .5), (4.2, 2.2, -9.2, 10, 6.5, 3, 7, .3)]
put('sbmgable', blackgable, 'modern', 5, 7.3, 'villa', boxes=[(0, -8.3, 3.4, 5.7, -2.5, 6.8), (-1.5, -.3, 3.4, .2, -2.5, .9), (2.7, -.3, .45, .1, -2.5, 1.3)])

def pavilion(m): # long low glass house between two thin slabs, terrace, stone core
    lot(m, -11.5, 11.5, -10.6, 0, .06, 'grass'); m.bx(-10.6, 10.6, -2.5, .42, -10.0, -1.6, 'CONCRETE', (.60, .60, .58), 0, 'd'); m.w = 5; m.bx(-11.2, 11.2, 3.42, 3.74, -10.3, -1.2, 'CONCRETE', (.66, .66, .64), 0, 'd'); m.w = 1; m.poly([(-11.2, 3.43, -10.3), (11.2, 3.43, -10.3), (11.2, 3.43, -1.2), (-11.2, 3.43, -1.2)], 'SIDING', (.50, .35, .23), 2); f, b = F(m, 'f', -3.2), F(m, 'b', -9.4); pane(f, -9.6, 3.2, .44, 3.42, 0, 5); pane(f, 6.0, 9.8, .44, 3.42, 0, 2); pane(b, -9.8, -6, .44, 3.42, 0, 2); pane(b, -3.2, 9.6, .44, 3.42, 0, 5); pane(F(m, 'l', -9.6), -9.4, -3.2, .44, 3.42, 0, 3); pane(F(m, 'r', 9.8), 3.2, 9.4, .44, 3.42, 0, 3)
    c = (3.2, 6.0, -9.7, -2.5); body(m, *c, .4, 4.6, 'STONE', (.52, .49, .45), 3, f=[(4.6, .44, 1.1, 2.5, 'D')]); flat(m, *c, 4.58, .1, .1, 'CONCRETE', CONCR); f.m.lights.append((4.6, 2.9, -1.9, 13, 8.5, 4, 10, .3)); [m.cyl((x, .42, z), (x, 3.42, z), .055, .055, 8, 'METAL', (.75, .75, .74)) for x in (-10.7, -5.4, 0, 10.7) for z in (-1.7,)]; [m.bx(*q, 'CONCRETE', (.62, .62, .60)) for q in ((3.6, 5.6, -.2, .28, -1.6, -1.15), (3.6, 5.6, -.2, .16, -1.15, -.7))]; F(m, 'f', -1.2).led(-11.0, 11.0, 3.44, .02, WARM, 45, .03); F(m, 'f', -1.6).led(-10.5, 10.5, .30, .03, WARM, 28, .025)
    m.bx(-9.0, -6.6, .42, .84, -2.7, -1.9, 'METAL', (.70, .68, .64)); m.bx(-9.0, -6.6, .84, 1.16, -2.85, -2.65, 'METAL', (.70, .68, .64)); m.bx(-6.1, -5.0, .60, .66, -2.6, -2.0, 'WOOD', CEDAR); [m.bx(x - .03, x + .03, .42, .60, -2.35, -2.25, 'METAL', DARK) for x in (-5.9, -5.2)]; tree(m, -10.0, -.9, 4.4, 1.2, .06, (.50, .58, .28), 250, 3); tree(m, 8.6, -.9, 3.6, 1.0, .06, (.60, .26, .17), 210, 6); hedge(m, -8.4, 2.6, -.42, -.10, .05, .6, (.40, .5, .32), 190 if not m.lod else 0); spots(m, ((-8, -2.2), (-3, -2.2), (0, -2.2), (8, -2.2), (1.8, -2.2)), 3.43, (15, 10, 5), 11); gatepost(m, 6.6, -.3, 1.2, CONCR, 'CONCRETE', '16'); m.bx(-2, .4, 3.74, 4.3, -8, -6.6, 'METAL', (.62, .63, .62)); solar(m, -9, -3, -8.6, 4.3, -5.4, 3.75, 6)
put('sbmpavilion', pavilion, 'modern', 11.5, 5.3, 'villa,garden', boxes=[(0, -5.8, 10.6, 4.2, -2.5, 3.8), (-2.9, -.26, 5.5, .16, -1, .6), (6.6, -.3, .45, .1, -1, 1.2)])

def canti(m): # split levels: a long timber-lined box hangs far over the carport
    lot(m, -6.6, 6.6, -12.4, 0, .06, 'concrete'); block(m, -6.2, .4, -11.8, -4.6, .06, 4.2, 'CONCRETE', CONCR, 0, fr=BLACK, f=[(-4.9, 1.5, 1.1, 2.3, 'D'), (-2.0, 1.6, 3.4, 2.2, '')], l=[(3.4, 2.2, 2.4, .8), (6, 1.6, .5, 2)], b=[(-3, 1.4, 2.4, 2.2)], r=[(5.6, 1.4, 1.2, 1.2)]); panels(F(m, 'f', -4.6), -6.2, .4, .06, 1.5, 1.65, .72); block(m, -2.4, 6.2, -10.6, -1.6, 4.3, 7.2, 'SIDING', OFFW, 3, under=('SIDING', (.50, .35, .23), 2), fr=BLACK, l=[(5, 5, 1.7, 1.2)], r=[(2.4, 5.7, 3.0, .6, 'n'), (6.6, 4.9, 1.2, 1.6)], b=[(0, 5, 2.4, 1.4), (4, 5, 1.7, 1.4)], sides='blr')
    f = F(m, 'f', -1.6); m.w = 3; [f.quad(*q, 0, 'SIDING', OFFW, 3, 2) for q in ((-2.4, -2.15, 4.3, 7.2), (5.95, 6.2, 4.3, 7.2), (-2.15, 5.95, 6.95, 7.2), (-2.15, 5.95, 4.3, 4.55))]; m.w = 1; g = F(m, 'f', -2.9)
    if m.lod < 2: [m.poly(q, 'WOOD', (.46, .31, .20)) for q in ([(-2.15, 4.55, -1.6), (5.95, 4.55, -1.6), (5.95, 4.55, -2.9), (-2.15, 4.55, -2.9)], [(-2.15, 6.95, -2.9), (5.95, 6.95, -2.9), (5.95, 6.95, -1.6), (-2.15, 6.95, -1.6)], [(-2.15, 4.55, -1.6), (-2.15, 4.55, -2.9), (-2.15, 6.95, -2.9), (-2.15, 6.95, -1.6)], [(5.95, 4.55, -2.9), (5.95, 4.55, -1.6), (5.95, 6.95, -1.6), (5.95, 6.95, -2.9)])]; pane(g, -2.15, 5.95, 4.55, 6.95, 0, 4); f.box(-2.15, 5.95, 4.6, 5.45, -.12, -.10, 'METAL', (.40, .48, .48), 0, ''); f.box(-2.15, 5.95, 5.45, 5.49, -.14, -.08, 'METAL', (.6, .6, .6), 0, ''); g.led(-2.0, 5.8, 6.90, .5, WARM, 50, .03)
    else: pane(f, -2.15, 5.95, 4.55, 6.95, .03, 4)
    m.bx(5.6, 6.1, .0, 4.3, -10.4, -7.6, 'CONCRETE', CONCR); m.bx(.4, 5.6, .05, 3.0, -10.5, -10.3, 'SIDING', (.24, .18, .14), 2); m.bx(5.85, 5.99, .0, 4.3, -2.1, -1.96, 'METAL', BLACK); step(m, -5.9, -3.7, -1.3, (.25, .47, .69, .91, 1.13, 1.35, 1.48), -4.6, (.58, .58, .56)); [m.cyl((x, .4, -1.5), (x, 2.4, -4.4), .018, .018, 5, 'METAL', BLACK) for x in (-3.72,)]; F(m, 'f', -4.6).led(-5.45, -4.35, 3.84, .03); spots(m, ((1.4, -3.4), (4.4, -3.4), (1.4, -7.2), (4.4, -7.2)), 4.3, (17, 11, 5.4), 11); drive(m, .8, 5.5, -10.3, -.05); m.bx(-6.5, -2.9, -2.5, .7, -.5, -.3, 'CONCRETE', CONCR, 0, 'd'); hedge(m, -6.4, -3, -1.2, -.52, .05, .9, (.42, .52, .32), 120 if not m.lod else 0); tree(m, -1.7, -1.0, 3.9, .95, .06, (.46, .56, .30), 230, 5); gatepost(m, -.4, -.35, 1.4, (.12, .12, .12), 'METAL', '9'); bike(m, 5.0, -9.4, 0.1, (.1, .1, .1)); F(m, 'l', -6.2, -4.6).kit('ac@4.8 meter@1 vent@5,3.4 gas@6.8'); m.lights.append((-4.9, 3.6, -3.9, 9, 6, 2.8, 8, .3))
put('sbmcanti', canti, 'modern', 6.6, 6.2, 'villa', boxes=[(-2.9, -8.2, 3.3, 3.6, -2.5, 5.5), (1.9, -6.1, 4.3, 4.5, 4.3, 7.3), (5.85, -9, .25, 1.4, -2.5, 4.3), (3, -10.4, 2.6, .1, -2.5, 3), (-4.7, -.4, 1.8, .1, -2.5, .8), (5.92, -2.03, .1, .1, 0, 4.3)])

def court(m): # closed white wall with one large opening where the courtyard tree looks out
    lot(m, -5.5, 5.5, -12.6, 0, .06, 'gravel'); x0, x1, z0, z1 = -5.3, 5.3, -12.2, -.5; w = ('SIDING', OFFW, 3); th = .24; Y = 5.2; f = F(m, 'f', z1); o0, o1, oy = -2.9, 1.7, 1.0
    [f.quad(*q, 0, *w, 2) for q in ((x0, o0, -2.5, Y), (o1, x1, -2.5, Y), (o0, o1, -2.5, oy), (o0, o1, 4.2, Y))]; b = F(m, 'b', z1 - th)
    if m.lod < 2: [b.quad(-q[1], -q[0], q[2], q[3], 0, *w, 2) for q in ((x0, o0, 0, Y), (o1, x1, 0, Y), (o0, o1, 0, oy), (o0, o1, 4.2, Y))]; [m.poly(q, *w[:2], 3) for q in ([(o0, oy, z1), (o1, oy, z1), (o1, oy, z1 - th), (o0, oy, z1 - th)], [(o0, 4.2, z1 - th), (o1, 4.2, z1 - th), (o1, 4.2, z1), (o0, 4.2, z1)], [(o0, oy, z1), (o0, oy, z1 - th), (o0, 4.2, z1 - th), (o0, 4.2, z1)], [(o1, oy, z1 - th), (o1, oy, z1), (o1, 4.2, z1), (o1, 4.2, z1 - th)])]
    m.bx(x0, x1, Y, Y + .05, z1 - th, z1 + .02, 'METAL', (.72, .72, .70)); cz = -4.6 # court between z1 and cz
    for s, x in ((1, x1), (-1, x0)): q = F(m, 'r' if s > 0 else 'l', x, z1); a = sorted((-z1, -cz)) if s > 0 else sorted((cz, z1)); q.quad(a[0], a[1], -2.5, Y, 0, *w, 2); F(m, 'l' if s > 0 else 'r', x - s * th).quad(*(sorted((cz, z1 - th)) if s > 0 else sorted((-z1 + th, -cz))), 0, Y, 0, *w, 2); m.bx(min(x, x - s * th), max(x, x - s * th), Y, Y + .05, cz, z1, 'METAL', (.72, .72, .70))
    block(m, x0, x1, z0, cz, .06, 5.2, *w, fr=BLACK, f=[(-2.2, .15, 5.4, 2.5, ''), (3.2, .15, 2.4, 2.5, ''), (-2.2, 3.2, 3.0, 1.5, '')], l=[(3, 3.2, 1.7, 1.0), (6, 1.4, .5, 2.4)], r=[(2, 3.2, .5, 1.6), (5.6, 1.2, 1.2, 1.2)], b=[(-2, .2, 3.0, 2.2), (2.4, 3.3, 1.7, 1.2)]); m.poly([(x0 + th, .30, cz), (x1 - th, .30, cz), (x1 - th, .30, cz + 1.3), (x0 + th, .30, cz + 1.3)][::-1], 'WOOD', (.5, .36, .24)); m.bx(x0 + th, x1 - th, 0, .299, cz + 1.28, cz + 1.3, 'WOOD', (.44, .3, .2))
    tree(m, -.7, -2.2, 6.4, 1.5, .06, (.42, .56, .28), 420, 3, 6); f.box(3.0, 4.1, .06, 2.45, .02, .07, 'WOOD', (.36, .24, .16)); f.box(3.16, 3.19, .9, 1.6, .07, .12, 'GALV'); f.led(2.9, 4.2, 2.5, .05); number(f, 4.6, 1.6, '27', BLACK); f.box(4.4, 4.85, 1.15, 1.3, 0, .03, 'METAL', BLACK); m.bx(2.9, 4.2, -.4, .16, z1, 0, 'CONCRETE', CONCR); m.bx(-1.2, -.9, .06, .12, -1.6, -1.3, 'EMISSIVE', WARM, 90); m.lights += [(-.7, .7, -1.4, 16, 10.5, 5, 9, .3), (3.6, 2.2, .3, 10, 6.4, 3, 8, .3), (0, 2.4, -4.2, 12, 8, 4, 8, .4)]; [leaves(m, (x, .2, -.22), (.32, .24, .16), 22, .11, (.44, .52, .32)) for x in (-4.6, -3.8, -2.4, -1.4, .3, 1.4)]; F(m, 'l', x0, cz).kit('ac@4.5 gas@7 vent@5,2.6'); F(m, 'r', x1, cz).kit('ac@4 meter@1 vent@3.6,2.6')
put('sbmcourt', court, 'modern', 5.5, 6.3, 'villa,small', boxes=[(0, -6.3, 5.3, 5.8, -2.5, 5.3)])

def terrace(m): # three storeys stepping back up a slope, each with a planted terrace; garage at the bottom
    st = (.52, .49, .45); E = [(-1.0, .0, 3.0), (-5.2, 3.0, 6.0), (-9.4, 6.0, 9.0)]; X = [(-5.6, 5.6), (-5.6, 3.8), (-3.4, 5.0)]; bk = -14.4
    for k, ((z1, y0, y1), (x0, x1)) in enumerate(zip(E, X)):
        mat = [('STONE', st, 1), ('SIDING', OFFW, 3), ('SIDING', (.34, .24, .17), 2)][k]; body(m, x0, x1, bk, z1, y0, y1, *mat, fr=BLACK, f=[] if k else [(-3.4, .05, 2.6, 2.4, 'Gk'), (-.4, .05, 2.6, 2.4, 'Gk'), (2.7, .1, 1.1, 2.4, 'D')], l=[(1.8, y0 + 1, 1.2, 1.3)] if k else [], r=[(1.8, y0 + 1, 1.7, 1.3)] if k else [(2, 1.6, 1.2, .6)], b=[(0, y0 + .8, 2.4, 1.4)] if k == 2 else [], sides='blr' if k else 'fblr'); f = F(m, 'f', z1)
        if k: f.quad(x0, x0 + .5, y0, y1, 0, *mat, 2); f.quad(x1 - .5, x1, y0, y1, 0, *mat, 2); pane(f, x0 + .5, x1 - .5, y0 + .05, y1, -.0 + .01, 3)
        nz = E[k + 1][0] if k < 2 else bk; m.w = 3; m.bx(x0 - .15, x1 + .15, y1 - .02, y1 + .24, nz - (.0 if k < 2 else .2), z1 + (.9 if k else .35), 'CONCRETE', (.68, .68, .66)); m.w = 1; k and m.poly([(x0 - .1, y1 - .025, z1), (x1 + .1, y1 - .025, z1), (x1 + .1, y1 - .025, z1 + .85), (x0 - .1, y1 - .025, z1 + .85)], 'SIDING', (.5, .35, .23), 2)
        if k < 2: g = F(m, 'f', z1 + (.9 if k else .35)); g.box(x0, x1, y1 + .24, y1 + 1.15, -.10, -.08, 'METAL', (.42, .50, .50), 0, ''); g.box(x0, x1, y1 + 1.15, y1 + 1.19, -.12, -.06, 'METAL', (.62, .62, .62), 0, ''); m.lod < 2 and [g.box(q - .015, q + .015, y1 + .24, y1 + 1.15, -.12, -.06, 'METAL', (.5, .5, .5)) for q in [x0 + (x1 - x0) * i / 7 for i in range(8)]]; m.bx(x0 + .2, x0 + 3.6, y1 + .24, y1 + .7, z1 - .55, z1 - .1, 'CONCRETE', CONCR, 0, 'd'); hedge(m, x0 + .25, x0 + 3.55, z1 - .52, z1 - .13, y1 + .66, y1 + 1.35, (.42, .52, .32), 110 if not m.lod else 0); m.lod < 2 and [m.bx(q, q + 1.4, y1 + .24, y1 + .62, z1 - 2.6, z1 - 1.9, 'METAL', (.72, .70, .66)) for q in (1.2,)]
        k and m.lights.append(((x0 + x1) / 2, y1 - .3, z1 + .5, 14, 9.4, 4.7, 11, .4)); k and f.led(x0 + .3, x1 - .3, y1 - .07, .85, WARM, 45, .03)
    f = F(m, 'f', -1.0); f.led(-4.8, 1.0, 2.62, .04); f.led(2.1, 3.3, 2.62, .04); number(f, 4.0, 1.7, '31', (.85, .85, .83)); f.box(3.75, 4.3, 1.3, 1.45, 0, .03, 'METAL', BLACK); lot(m, -5.8, 5.8, -1.0, 0, .05, 'concrete'); m.lights += [(-2, 2.5, -.3, 14, 9, 4.4, 10, .3), (2.7, 2.4, -.4, 9, 6, 3, 7, .3)]; leaves(m, (5.0, .5, -.5), (.5, .55, .36), 50, .14); tree(m, -4.5, -7.6, 3.0, .85, 6.2, (.48, .57, .30), 170, 4); m.bx(1.0, 2.6, 9.2, 9.9, -13.4, -12.4, 'METAL', (.6, .61, .6)); solar(m, -3, .4, -13.6, 9.75, -11, 9.26, 4)
put('sbmterrace', terrace, 'modern', 5.8, 7.25, 'villa', boxes=[(0, -7.7, 5.6, 6.7, -2.5, 3.2), (-.9, -9.8, 4.7, 4.6, 3, 6.2), (.8, -11.9, 4.2, 2.5, 6, 9.2)])

def roofgarden(m): # brick-screen cube whose whole roof is a garden with a pergola
    lot(m, -5.2, 5.2, -11.6, 0, .06, 'paving'); br = (.40, .34, .31); body(m, -4.9, 4.9, -11.2, -1.4, .06, 6.4, 'SIDING', br, 5, fr=BLACK, f=[(-3.0, .1, 3.0, 2.5, 'Gk'), (.3, .1, 1.1, 2.4, 'D'), (3.1, .15, 2.6, 2.5, ''), (-2.6, 3.6, 3.8, 2.2, ''), (2.8, 3.3, 3.2, 2.5, '')], l=[(3, 3.8, 1.2, 1.6), (7, 1, 1.2, 1.4), (7, 4, 1.7, 1.2)], r=[(2.5, 3.8, 1.2, 1.6), (6, 1, 1.2, 1.4), (7, 4, 1.7, 1.2)], b=[(-2, .2, 3, 2.2), (2, 3.8, 2.4, 1.5)]); f = F(m, 'f', -1.4); flat(m, -4.9, 4.9, -11.2, -1.4, 6.4, .45, .14, 'SIDING', br, 5)
    if m.lod < 2: # pierced screen of bricks in front of one window
        for r_ in range(13 if not m.lod else 6): y = 3.32 + r_ * (.19 if not m.lod else .41); [f.box(1.25 + c * .46 + .23 * (r_ % 2), 1.25 + c * .46 + .23 * (r_ % 2) + .30, y, y + (.10 if not m.lod else .2), .06, .17, 'SIDING', br, 5) for c in range(7) if r_ % 2 == 0 or c < 6]
        f.box(1.15, 4.6, 3.18, 3.30, 0, .20, 'METAL', BLACK); f.box(1.15, 4.6, 5.86, 5.96, 0, .20, 'METAL', BLACK)
    else: f.quad(1.2, 4.6, 3.3, 5.9, .08, 'SIDING', tuple(c * .8 for c in br), 5)
    f.balcony(-4.7, -.4, 3.35, 1.1, 'bars', BLACK); f.canopy(-.6, 1.4, 2.75, 1.0, .08, BLACK); f.led(-4.5, -1.5, 2.66, .04); spots(m, ((.4, -.7), (.9, -.7), (-3.0, -.7)), 2.75); m.w = 2; m.poly([(-4.7, 6.52, -1.6), (4.7, 6.52, -1.6), (4.7, 6.52, -11), (-4.7, 6.52, -11)], 'TERRAIN', (.2, 0, 0)); m.w = 1
    hedge(m, -4.7, 4.7, -2.15, -1.62, 6.4, 7.35, (.42, .54, .32), 230 if not m.lod else 0); tree(m, -3.6, -3.4, 3.8, 1.2, 6.5, (.44, .57, .30), 230, 5); tree(m, 3.8, -3.2, 3.0, .95, 6.5, (.60, .28, .18), 190, 9); [leaves(m, (x, 6.75, -4.8), (.6, .45, .5), 34, .15, (.46, .56, .32), 5) for x in (-2.0, 4.1)]; [m.bx(x - .06, x + .06, 6.5, 9.0, z - .06, z + .06, 'WOOD', SLAT) for x in (-1.4, 2.4) for z in (-3.4, -6.8)]; [m.bx(-1.6, 2.6, 9.0, 9.14, z - .05, z + .05, 'WOOD', SLAT) for z in (-3.4, -6.8)]; [m.bx(x - .03, x + .03, 9.14, 9.26, -7.1, -3.1, 'WOOD', SLAT) for x in [-1.5 + k * .4 for k in range(11 if not m.lod else 0)]]; m.lod and m.poly([(-1.6, 9.2, -3.1), (2.6, 9.2, -3.1), (2.6, 9.2, -7.1), (-1.6, 9.2, -7.1)], 'WOOD', SLAT); body(m, -4.6, -1.8, -11, -8, 6.4, 8.9, 'SIDING', OFFW, 3, f=[(-3.2, 6.55, 2.0, 2.1, '')], top='ROOF')
    m.tube([V(-1.4, 8.8, -3.4), V(.5, 8.5, -3.4), V(2.4, 8.8, -3.4)], .012, 4, 'RUBBER', WHITE, 1); [m.cyl((x, y - .12, -3.4), (x, y, -3.4), .05, .04, 7, 'EMISSIVE', WARM, 90) for x, y in ((-.9, 8.7), (-.1, 8.57), (.6, 8.5), (1.3, 8.6), (2.0, 8.72))]; m.lights.append((.5, 8.3, -3.4, 15, 9.6, 4.4, 11, .3)); gatepost(m, 4.4, -.3, 1.4, br, 'CONCRETE', '4'); pots(m, 1.6, 3.6, -.9, 3, .06, 71); drive(m, -4.5, -1.5, -1.4, 0); F(m, 'l', -4.9, -1.4).kit('ac@5 ac@8.8 vent@5,2.8'); F(m, 'r', 4.9, -1.4).kit('ac@4.4 meter@1 gas@8 vent@4.2,2.8'); f.bracket(4.6, 6.0)
put('sbmroofgarden', roofgarden, 'modern', 5.2, 5.8, 'villa,garden', boxes=[(0, -6.3, 4.9, 4.9, -2.5, 6.9), (4.4, -.3, .45, .1, -2.5, 1.4)])

def row4(m): # four narrow town houses, each with its own front, alternately stepping forward
    C = [('CONCRETE', CONCR, 0), ('SIDING', (.26, .19, .14), 2), ('SIDING', OFFW, 3), ('SIDING', (.42, .27, .22), 5)]; lot(m, -9.6, 9.6, -12, 0, .05, 'paving'); W = 4.7
    for k in range(4):
        x0 = -9.4 + W * k; x1 = x0 + W; z1 = -1.6 - .7 * (k % 2); H1 = [8.6, 9.0, 8.6, 9.2][k]; mt = C[k]; a = (x0 + x1) / 2; sd = 'f' + 'lr'; w = [[(a, 3.3, 3.6, 2.3, ''), (a - .9, 6.3, .5, 1.9), (a + .8, 6.6, 2.0, 1.2, '')], [(a, 3.2, 3.8, 2.4, ''), (a, 6.2, 3.8, 2.0, '')], [(a - .9, 3.3, 1.8, 2.3, ''), (a + 1.4, 3.3, .5, 2.3), (a, 6.7, 3.6, .8, 'n')], [(a + .7, 3.3, 2.4, 2.3, ''), (a - 1.3, 3.3, .6, 2.3), (a - 1.3, 6.3, .6, 2.0), (a + .7, 6.3, 2.4, 2.0, '')]][k]
        block(m, x0, x1, -11.6, z1, 2.8, H1, *mt, fr=BLACK, f=w, l=[(3, 6.4, 1.2, 1.2), (6.6, 3.8, 1.2, 1.2)] if k == 0 else [], r=[(3, 6.4, 1.2, 1.2), (6.6, 3.8, 1.2, 1.2)] if k == 3 else [], b=[(a, 3.6, 2.4, 1.6), (a, 6.4, 2.4, 1.6)], under=('SIDING', (.46, .32, .21), 2)); body(m, x0, x1, -11.6, z1 - 1.5, .05, 2.8, 'SIDING', (.16, .16, .165), 6, fr=BLACK, f=[(a - .75, .08, 2.8, 2.35, 'Gk'), (a + 1.6, .1, 1.0, 2.35, 'D')], b=[(a, .2, 2.4, 2.1)], sides='fb' + ('l' if k == 0 else '') + ('r' if k == 3 else '')); [m.bx(x - .10, x + .10, -2.5, 2.8, z1 - 1.5, z1, mt[0], mt[1], mt[2], 'du') for x in (x0 + .101, x1 - .101)]
        f = F(m, 'f', z1); g = F(m, 'f', z1 - 1.5); f.led(x0 + .25, x1 - .25, 2.79, -.12, WARM, 50); spots(m, ((a + 1.5, z1 - .7), (a - .8, z1 - .7)), 2.8, (12, 8, 3.9), 8); number(g, a + .85, 1.75, str(k + 1)); g.box(a + .72, a + .98, 1.3, 1.6, 0, .05, 'METAL', (.5, .5, .5)); drive(m, a - 2.1, a + .6, z1 - 1.4, -.02, .07); m.bx(x1 - .55, x1 - .05, 0, .45, z1 + .15, z1 + .65, 'CONCRETE', CONCR); leaves(m, (x1 - .3, .85, z1 + .4), (.26, .5, .26), 34, .13, (.42, .54, .30), k); k == 1 and slats(f, x0 + .2, x1 - .2, 6.0, 8.6, .14, .13, .045, SLAT); k in (0, 2) and f.balcony(x0 + .3, x1 - .3, 3.2, .85, 'glass'); k == 3 and f.balcony(a - .6, x1 - .15, 3.2, .85, 'bars', BLACK); m.lod == 0 and f.pipe(x1 - .08, H1, 2.85, BLACK); m.bx(a - .5, a + .5, H1 + .02, H1 + .8, -9, -8.2, 'METAL', (.62, .63, .62))
    F(m, 'l', -9.4, -1.6).kit('ac@5 vent@4,5.4 meter@2.6 gas@8'); F(m, 'r', 9.4, -2.3).kit('ac@5 vent@4,5.4 meter@2.6 gas@8')
put('sbmrow', row4, 'modern', 9.6, 6, 'flat', 'mid', boxes=[(0, -7.7, 9.4, 3.9, -2.5, 9), (0, -2.8, 9.4, 1.2, 2.8, 9)])

def boutique(m): # five storeys, balconies as deep trays of concrete with timber soffits and planters
    x0, x1, z0, z1 = -8.4, 8.4, -14.4, -2.4; dk = (.17, .165, .16); m.lod < 2 and m.bx(-8.8, 8.8, -2.5, .12, -14.8, 0, 'STONE', (.44, .43, .41), 2, 'd'); Fh = 3.3; n = 5; H1 = 4.0 + Fh * 4; body(m, x0, x1, z0, z1, .1, H1, 'SIDING', dk, 6, fr=BLACK, l=[(3 + 4.5 * q, 4.9 + Fh * k, 1.4, 1.6, 'n') for k in range(4) for q in (0, 1)], r=[(3 + 4.5 * q, 4.9 + Fh * k, 1.4, 1.6, 'n') for k in range(4) for q in (0, 1)], b=[(x, 4.9 + Fh * k, 2.4, 1.5, 'n') for k in range(4) for x in (-5, 0, 5)], sides='blr'); f = F(m, 'f', z1); flat(m, x0, x1, z0, z1, H1, .5, .16, 'CONCRETE', (.62, .62, .60))
    for k in range(4):
        y = 4.0 + Fh * k; f.quad(x0, x1, y, y + Fh, 0, 'SIDING', dk, 6, 2); pane(f, x0 + .3, -.5, y + .05, y + 2.75, .03, 3); pane(f, .5, x1 - .3, y + .05, y + 2.75, .03, 3); o = [0, .9, 0, .9][k]; a0, a1 = x0 - .35 + o, x1 + .35 - (.9 - o); D = 2.0; m.w = 3; f.box(a0, a1, y - .34, y - .02, .0, D, 'CONCRETE', (.66, .66, .64)); m.w = 1; m.lod < 2 and m.poly([f.P(a0 + .06, y - .355, .06), f.P(a1 - .06, y - .355, .06), f.P(a1 - .06, y - .355, D - .06), f.P(a0 + .06, y - .355, D - .06)][::-1], 'WOOD', (.48, .33, .22)); f.box(a0, a1, y - .02, y + .42, D - .55, D, 'CONCRETE', (.66, .66, .64)); f.box(a0 + .1, a1 - .1, y + .42, y + 1.12, D - .06, D - .04, 'METAL', (.40, .47, .47), 0, ''); f.box(a0 + .1, a1 - .1, y + 1.12, y + 1.16, D - .08, D - .02, 'METAL', (.6, .6, .6), 0, ''); f.box(-.12, .12, y - .02, y + Fh - .34, 0, D - .5, 'CONCRETE', (.66, .66, .64)); f.led(a0 + .2, a1 - .2, y - .39, D - .12, WARM, 34, .03)
        for i in range(5 if not m.lod else 3): r = dice(k, i); x = a0 + .7 + (a1 - a0 - 1.4) * i / (4 if not m.lod else 2) + r.uniform(-.3, .3); leaves(m, f.P(x, y + .62, D - .32), (r.uniform(.4, .85), r.uniform(.25, .5), .27), 20, .15, r.choice([(.44, .56, .30), (.38, .50, .30), (.54, .58, .32)]), i + k * 7)
        m.lod == 0 and [m.bx(x - .45, x + .45, y, y + .45, z1 + .35, z1 + 1.0, 'METAL', q) for x, q in ((-6 + k, (.62, .58, .52)), (3 + k, (.30, .30, .31)))]
    f.quad(x0, -3.4, .1, 4, 0, 'STONE', (.42, .40, .37), 1, 2); f.quad(3.6, x1, .1, 4, 0, 'STONE', (.42, .40, .37), 1, 2); pane(f, -3.4, 3.6, .14, 3.4, 0, 4); f.quad(-3.4, 3.6, 3.4, 4, .0, 'WOOD', (.44, .30, .2)); f.win(6.0, .12, 3.6, 2.7, 'Gk', rec=-.03); slats(f, -8.2, -3.6, .15, 3.6, .14, .16, .05, SLAT); spots(m, ((0, -1.4), (-2, -1.4), (6, -1.4), (-6, -1.4), (2, -1.4)), 3.64, (19, 12.5, 6.2), 13); write(f, 'KAZE NO MORI', -5.9, 2.75, .30, .19, (.88, .84, .74), 'METAL', 50); [m.bx(p, q, -.4, .55, -.55, -.1, 'CONCRETE', (.62, .62, .60)) for p, q in ((-8.7, -1.6), (1.6, 3.6))]; hedge(m, -8.6, -1.7, -.5, -.15, .5, 1.05, (.42, .52, .32), 130 if not m.lod else 0); hedge(m, 1.7, 3.5, -.5, -.15, .5, 1.05, (.42, .52, .32), 40 if not m.lod else 0);
    m.bx(-3.2, 3.2, H1 + .0, H1 + 2.6, -12.5, -7.5, 'SIDING', dk, 6, 'd'); m.lod < 2 and m.bx(-3.5, 3.5, H1 + 2.6, H1 + 2.75, -12.8, -7.0, 'CONCRETE', (.62, .62, .60)); m.lod < 2 and pane(F(m, 'f', -7.5), -2.8, 2.8, H1 + .1, H1 + 2.5, .03, 2); [m.bx(x - .5, x + .5, H1 + .1, H1 + 1.1, z - .4, z + .4, 'METAL', (.6, .61, .6)) for x in (-6, -4.6, 5, 6.4) for z in (-11,)]; F(m, 'r', x1, z1).kit('meter@1 pipe@.3 pipe@11.6', H1); F(m, 'l', x0, z1).kit('gas@9 pipe@11.6', H1)
put('sbmboutique', boutique, 'modern', 8.8, 7.4, 'flat', 'mid', boxes=[(0, -8.4, 8.4, 6, -2.5, 17.2), (0, -1.4, 8.4, 1, 3.6, 17), (-5.1, -.33, 3.5, .23, -1, 1), (2.6, -.33, 1, .23, -1, 1)])

def villa(m): # villa round a lit pool: two long roofs, water to the street, steel gate
    lot(m, -12, 12, -19, 0, .10, 'paving'); wt = (.90, .89, .86); m.w = 3; [m.poly(q, 'TERRAIN', (.2, 0, 0)) for q in ([(-11.6, .125, -.7), (-6.8, .125, -.7), (-6.8, .125, -8.8), (-11.6, .125, -8.8)][::1], [(-6.4, .125, -.7), (3.6, .125, -.7), (3.6, .125, -2.2), (-6.4, .125, -2.2)])]; m.w = 1
    block(m, -11, 5.0, -18.2, -10.4, .1, 3.5, 'SIDING', wt, 3, fr=BLACK, l=[(4, .5, 2.4, 2.2)], b=[(-7, .3, 3, 2.3), (0, .3, 3, 2.3)], sides='blr', top=None); f = F(m, 'f', -10.4); pane(f, -11, 5.0, .15, 3.5, 0, 7); m.w = 4; m.bx(-11.6, 6.0, 3.5, 3.85, -18.7, -8.6, 'CONCRETE', (.74, .73, .71), 0, 'd'); m.w = 1; m.poly([(-11.6, 3.51, -18.7), (6.0, 3.51, -18.7), (6.0, 3.51, -8.6), (-11.6, 3.51, -8.6)], 'SIDING', (.52, .37, .24), 2); F(m, 'f', -8.6).led(-11.5, 5.9, 3.53, .02, WARM, 60, .05)
    block(m, 3.2, 11.4, -17.8, -7.0, 3.86, 7.0, 'STONE', (.50, .47, .43), 1, under=('SIDING', (.52, .37, .24), 2), fr=BLACK, l=[(3, 4.4, 3.0, 2.0, '')], r=[(3, 4.6, 2.4, 1.6), (8, 4.6, 1.7, 1.4)], b=[(6, 4.6, 2.4, 1.5), (9.4, 4.6, 1.7, 1.5)], sides='blr'); g = F(m, 'f', -7.0); [g.quad(*q, 0, 'STONE', (.50, .47, .43), 1, 2) for q in ((3.2, 3.6, 3.86, 7), (11.0, 11.4, 3.86, 7), (3.6, 11.0, 6.7, 7.0), (3.6, 11.0, 3.86, 4.1))]; pane(g, 3.6, 11.0, 4.1, 6.7, .0, 3); g.balcony(3.4, 11.2, 4.1, 1.2, 'glass'); g.led(3.3, 11.3, 3.88, .03, WARM, 60, .05); body(m, 5.4, 11.0, -17.4, -10.6, .1, 3.86, 'SIDING', (.20, .19, .18), 6, f=[(8.2, .15, 5.0, 2.6, 'Gk')], r=[(4, 2.4, 2.4, .6)], b=[(8, 1, 1.7, 1.2)], sides='fbr'); [m.bx(x - .09, x + .09, .05, 3.86, -7.5, -7.32, 'METAL', BLACK) for x in (5.6, 11.1)]
    px0, px1, pz0, pz1 = -6.0, 3.0, -7.4, -3.2; wtr = (.10, .62, .72); m.w = 4; m.poly([(px0, .17, pz1), (px1, .17, pz1), (px1, .17, pz0), (px0, .17, pz0)], 'EMISSIVE', wtr, 13); m.w = 1; [m.bx(*q, 'STONE', (.70, .68, .64), 2) for q in ((px0 - .4, px1 + .4, .0, .25, pz1, pz1 + .4), (px0 - .4, px1 + .4, .0, .25, pz0 - .4, pz0), (px0 - .4, px0, .0, .25, pz0, pz1), (px1, px1 + .4, .0, .25, pz0, pz1))]; m.lights += [(-3.6, .9, -5.3, 2.2, 13, 17, 11, .8), (.8, .9, -5.3, 2.2, 13, 17, 11, .8), (-4, 3.2, -9.3, 20, 13, 6.4, 13, .5), (8.2, 3.5, -8.8, 20, 13, 6.4, 13, .4)]; [m.cyl((x, .25, -3.35), (x, 1.0, -3.35), .018, .018, 5, 'GALV') for x in (2.0, 2.45)]
    for x in (-5.2, -3.9, -2.6): m.poly([(x - .32, .45, -7.95), (x + .32, .45, -7.95), (x + .32, .42, -9.0), (x - .32, .42, -9.0)], 'SIDING', (.84, .83, .80), 6); m.poly([(x - .32, .42, -9.0), (x + .32, .42, -9.0), (x + .32, .95, -9.55), (x - .32, .95, -9.55)], 'SIDING', (.84, .83, .80), 6); m.lod < 2 and m.bx(x - .30, x + .30, .1, .40, -8.95, -8.1, 'WOOD', CEDAR)
    m.bx(-11.9, 4.0, -2.5, 1.35, -.42, -.18, 'SIDING', wt, 3, 'd'); m.bx(-11.95, 4.05, 1.35, 1.40, -.45, -.15, 'METAL', (.6, .6, .58)); F(m, 'f', -.18).led(-11.6, 3.6, .14, .04, WARM, 34, .03); [m.bx(x - .22, x + .22, -2.5, 1.9, -.52, -.08, 'STONE', (.50, .47, .43), 1) for x in (4.3, 11.75)]; slats(F(m, 'f', -.3), 4.6, 8.0, .18, 1.7, .03, .11, .03, BLACK, 'METAL'); m.bx(4.55, 8.05, .14, .20, -.34, -.24, 'METAL', BLACK); m.bx(4.55, 8.05, 1.68, 1.74, -.34, -.24, 'METAL', BLACK); [m.box((x, 1.97, -.3), (.16, .06, .16), 'EMISSIVE', WARM, 60) for x in (4.3, 11.75)]; number(F(m, 'f', -.18), 3.2, .95, '88', BLACK); drive(m, 5.4, 11.2, -10.5, -.5, .115)
    tree(m, -9.6, -2.4, 6.0, 1.8, .1, (.42, .55, .28), 330, 3, 6); tree(m, -9.9, -6.6, 4.6, 1.4, .1, (.50, .58, .30), 240, 8); niwaki(m, .6, -1.4, 2.4, .1, 6); [leaves(m, (x, .4, -1.3), (.55, .36, .42), 26, .14, (.44, .54, .32)) for x in (-7.4, -4.6, -2.2, 2.8)]; [ground_light(m, x, -1.0, .35) for x in (-6, -1)]; F(m, 'r', 11.0, -10.6).kit('ac@3 ac@5.4 meter@1.4', 3.6); [m.bx(x - .6, x + .6, 3.85, 4.6, -16, -15.2, 'METAL', (.62, .63, .62)) for x in (-8, -6)]
put('sbmvilla', villa, 'modern', 12, 9.5, 'villa,garden', 'mid', boxes=[(-3, -14.3, 8, 3.9, -2.5, 3.9), (7.8, -14, 3.6, 3.6, -2.5, 7.2), (7.3, -8.7, 4.1, 1.7, 3.86, 7.2), (-3.95, -.3, 8, .13, -2.5, 1.4), (6.2, -.3, 2, .1, 0, 1.75), (11.75, -.3, .22, .22, -1, 1.9)])

def curved(m): # corner house: a white wall bends round, a ribbon window follows it
    lot(m, -5.4, 5.4, -10.8, 0, .06, 'gravel'); R1 = 3.6; n = 10 if m.lod == 0 else 6 if m.lod == 1 else 3; x0, x1, z0, z1 = -5.0, 5.0, -10.4, -.8; P = [(x0, z1)] + [(x1 - R1 + math.sin(pi / 2 * k / n) * R1, z1 - R1 + math.cos(pi / 2 * k / n) * R1) for k in range(n + 1)] + [(x1, z0)]; L = 0; w = ('SIDING', OFFW, 3); Y0, Y1 = -.0, 6.6
    for i, ((a, b), (c, d)) in enumerate(zip(P, P[1:])):
        l = math.hypot(c - a, d - b); arc = 0 < i <= n; last = i == n + 1; e = V((d - b) / l * -1, 0, (c - a) / l); q = lambda u, v, y0, y1, o, mat, col, par, uv=None: m.poly([(a + (c - a) * u + e.x * o, y0, b + (d - b) * u + e.z * o), (a + (c - a) * v + e.x * o, y0, b + (d - b) * v + e.z * o), (a + (c - a) * v + e.x * o, y1, b + (d - b) * v + e.z * o), (a + (c - a) * u + e.x * o, y1, b + (d - b) * u + e.z * o)], mat, col, par, uv or [(L + l * u, y0), (L + l * v, y0), (L + l * v, y1), (L + l * u, y1)], arc)
        m.w = 3; q(0, 1, -2.5, 3.9, 0, *w); q(0, 1, 5.3, Y1, 0, *w); W0 = .35 if i == 0 else 0; W1 = .45 if last else 1; k = max(1, round(l * (W1 - W0) / 2.2)) if m.lod < 2 else 1
        for j in range(k): u, v = W0 + (W1 - W0) * j / k, W0 + (W1 - W0) * (j + 1) / k; ww = round(l * (v - u), 1); q(u, v, 3.9, 5.3, -.10 if m.lod < 2 else 0, 'HOUSEWIN', WHITE, housewin(max(.5, ww), 1.4, i * 3 + j), [(0, 0), (l * (v - u), 0), (l * (v - u), 1.4), (0, 1.4)])
        if W0: q(0, W0, 3.9, 5.3, 0, *w)
        if W1 < 1: q(W1, 1, 3.9, 5.3, 0, *w)
        m.w = 1; m.lod < 2 and [q(W0, W1, y, y + .06, o, 'METAL', BLACK, 0) for y, o in ((3.86, .02), (5.28, .02))]; m.w = 2; q(0, 1, Y1, Y1 + .06, .03, 'METAL', (.70, .70, .68), 0); m.w = 1; L += l
    body(m, x0, x1, z0, z1, -.0 if m.lod < 2 else -2.5, Y1, *w, sides='bl', l=[(3, 4, 1.7, 1.2), (7, 1, 1.2, 1.4)], b=[(-2, .3, 2.4, 2.2), (2, 4, 1.7, 1.3)], fr=BLACK); m.w = 3; m.poly([(x, Y1 - .15, z) for x, z in P] + [(x0, Y1 - .15, z0)], 'ROOF'); m.w = 1; f = F(m, 'f', z1); f.box(-4.7, -1.9, .08, 2.6, .02, .05, 'METAL', (.22, .22, .23)); m.lod == 0 and [f.box(-4.7, -1.9, .08 + k * .25, .10 + k * .25, .05, .06, 'METAL', (.12, .12, .12), 0, 'blr') for k in range(1, 10)]; f.box(-1.2, -.1, .10, 2.5, .02, .07, 'WOOD', (.46, .30, .19)); f.box(-.24, -.21, .9, 1.7, .07, .12, 'GALV'); f.canopy(-5.0, .4, 2.72, 1.0, .10, (.88, .88, .86)); spots(m, ((-.6, -.3), (-3.3, -.3)), 2.71); f.led(-4.7, -1.9, 2.66, .05)
    c = V(x1 - R1, 0, z1 - R1)
    for k in range(9 if m.lod == 0 else 5 if m.lod == 1 else 0): # low bed of plants that follows the curve
        a = pi / 2 * (k + .5) / (9 if m.lod == 0 else 5); leaves(m, (c.x + math.sin(a) * (R1 + .32), .32, c.z + math.cos(a) * (R1 + .32)), (.36, .34, .28), 26, .12, [(.44, .56, .32), (.40, .50, .30), (.56, .54, .34)][k % 3], k)
    number(f, .45, 1.7, '14', BLACK); f.box(.3, .75, 1.25, 1.4, 0, .03, 'METAL', BLACK); F(m, 'l', x0, z1).kit('ac@3.2 gas@8.6 vent@5,2.8 meter@1'); F(m, 'r', x1, z1).kit('ac@7.8 vent@8.4,3.2'); m.bx(-3, -1.8, Y1 - .1, Y1 + .75, -8, -7, 'METAL', (.6, .61, .6)); drive(m, -4.8, -1.8, z1, 0)
put('sbmcurve', curved, 'modern', 5.4, 5.4, 'corner,small', boxes=[(-1.8, -5.6, 3.2, 4.8, -2.5, 6.6), (3.2, -7.4, 1.8, 3, -2.5, 6.6), (2.6, -3.4, 1.4, 1.6, -2.5, 6.6)])

def slim(m): # four storeys on a plot four metres wide, front of glass and perforated steel
    x0, x1, z0, z1 = -2.1, 2.1, -10.6, -.5; C = ('CONCRETE', CONCR, 0); m.lod < 2 and m.bx(x0 - .02, x1 + .02, -2.5, .1, z0, 0, 'CONCRETE', CON, 0, 'd'); body(m, x0, x1, z0, z1, .1, 11.8, *C, fr=BLACK, l=[(2.6, 4, .5, 1.8, 'n'), (6, 7, 1.2, 1.2), (6, 1.4, 1.2, 1), (8, 10, .8, .8)], r=[(3, 6.8, .5, 1.8, 'n'), (6.6, 4, 1.2, 1.2), (6, 9.6, 1.2, 1.2)], b=[(0, y, 2.4, 1.6) for y in (.6, 3.8, 6.8, 9.8)], sides='blr'); f = F(m, 'f', z1); flat(m, x0, x1, z0, z1, 11.8, .3, .1, *C); f.quad(x0, x0 + .2, .1, 11.8, 0, *C, 2); f.quad(x1 - .2, x1, .1, 11.8, 0, *C, 2)
    for k in range(3): y = 3.0 + 2.95 * k; pane(f, x0 + .2, x1 - .2, y + .15, y + 2.8, .0, 2); f.box(x0 + .2, x1 - .2, y - .15, y + .15, 0, .12, 'METAL', BLACK)
    f.box(x0 + .2, x1 - .2, 11.6, 11.8, 0, .12, 'METAL', BLACK); f.balcony(x0 + .2, x1 - .2, 6.05, .9, 'bars', BLACK)
    if m.lod < 2: slats(f, x0 + .25, .25, 9.05, 11.6, .5, .11 if not m.lod else .15, .05, (.30, .30, .31), 'METAL', True); [f.box(a - .02, a + .02, 9.0, 11.65, .40, .46, 'METAL', BLACK) for a in (x0 + .3, .2)]; [f.box(x0 + .25, .25, y, y + .04, 0, .5, 'METAL', BLACK) for y in (9.0, 11.6)]
    else: f.quad(x0 + .25, .25, 9.05, 11.6, .5, 'METAL', (.24, .24, .25))
    f.win(-.75, .12, 2.3, 2.5, 'Gk', rec=-.03); f.win(1.2, .12, 1.0, 2.5, 'D', rec=-.03); f.quad(x0 + .2, x1 - .2, .1, 2.85, .0, 'METAL', (.13, .13, .135)); f.led(x0 + .25, x1 - .25, 2.72, .04); spots(m, ((1.2, -.2),), 2.84); number(f, .52, 1.9, '2'); panels(F(m, 'l', x0, z1), -10.6, -.5, .1, 1.3, 1.8, .6); panels(F(m, 'r', x1, z1), .5, 10.6, .1, 3.7, 1.8, .9); pots(m, 1.45, 1.95, -.15, 1, .1, 3); F(m, 'l', x0, z1).kit('ac@4 pipe@9.8 vent@4.6,5.4 vent@4.6,8.4 meter@8.6 gas@9.2', 11.6); F(m, 'r', x1, z1).kit('acw@5,6.4 ac@4.4 vent@8,2.6 vent@8,8.6 pipe@.4', 11.6); f.bracket(1.9, 8.6); m.lights.append((0, 5.6, .1, 9, 6, 3, 8, .3)); m.bx(-1, .2, 11.9, 12.7, -8, -7.2, 'METAL', (.6, .61, .6))
put('sbmslim', slim, 'modern', 2.15, 5.3, 'small')

def butterfly(m): # cedar house under a butterfly roof, clerestory glass right under the wings
    lot(m, -7.4, 7.4, -11.6, 0, .06, 'grass'); x0, x1, z0, z1 = -6.6, 4.4, -11, -3.2; cd = (.50, .34, .22); body(m, x0, x1, z0, z1, .3, 3.0, 'SIDING', cd, 2, fr=BLACK, f=[(-4.4, .4, 3.4, 2.4, ''), (-1.3, .35, 1.1, 2.4, 'Dk'), (2.0, .4, 3.8, 2.4, '')], l=[(2.6, .5, 2.4, 2.2), (6, 1.4, 1.2, 1)], r=[(2.6, .5, 2.4, 2.2), (6, 1.4, 1.2, 1)], b=[(-4, 1, 2.4, 1.4), (1, 1, 2.4, 1.4)]); base(m, x0, x1, z0, z1, .3); v = -1.6; Yr = lambda x: 3.55 + (abs(x - v) * .27 if x < v else abs(x - v) * .30)
    for c, z, s in (('f', z1, 1), ('b', z0, -1)):
        f = F(m, c, z)
        for i, (p, q) in enumerate(((x0, -4.1), (-4.1, v), (v, 1.4), (1.4, x1))): o = [(p, 3.0, z), (q, 3.0, z), (q, Yr(q), z), (p, Yr(p), z)]; m.w = 3; m.poly(o if s > 0 else [o[1], o[0], o[3], o[2]], 'HOUSEWIN', WHITE, housewin(q - p, 2.0, i + 20), [(abs(t[0] - p), t[1] - 3.0) for t in (o if s > 0 else [o[1], o[0], o[3], o[2]])]); m.w = 1; m.lod < 2 and m.bx(p - .035, p + .035, 3.0, Yr(p), z - .04, z + .04, 'METAL', BLACK)
        m.lod < 2 and f.box(*sorted((f.at((x0, 0, 0)), f.at((x1, 0, 0)))), 2.95, 3.05, 0, .05, 'METAL', BLACK)
    for x, s in ((x0, -1), (x1, 1)): q = F(m, 'l' if s < 0 else 'r', x); a = (z0, z1) if s < 0 else (-z1, -z0); q.quad(*a, 3.0, Yr(x), 0, 'HOUSEWIN', WHITE, housewin(6.3, 1.8, 33), [(0, 0), (z1 - z0, 0), (z1 - z0, Yr(x) - 3), (0, Yr(x) - 3)])
    Z0, Z1 = z0 - .8, z1 + 1.5; m.w = 5
    for p, q in ((x0 - 1.0, v), (v, x1 + 1.1)): t = .24; m.poly([(p, Yr(p) + t, Z1), (q, Yr(q) + t, Z1), (q, Yr(q) + t, Z0), (p, Yr(p) + t, Z0)], 'METAL', (.20, .21, .22)); m.poly([(p, Yr(p), Z0), (q, Yr(q), Z0), (q, Yr(q), Z1), (p, Yr(p), Z1)], 'SIDING', (.52, .37, .24), 2); m.poly([(p, Yr(p), Z1), (q, Yr(q), Z1), (q, Yr(q) + t, Z1), (p, Yr(p) + t, Z1)], 'METAL', BLACK); m.poly([(q, Yr(q), Z0), (p, Yr(p), Z0), (p, Yr(p) + t, Z0), (q, Yr(q) + t, Z0)], 'METAL', BLACK); m.w = 3; e = p if q == v else q; w = [(e, Yr(e), Z1), (e, Yr(e), Z0), (e, Yr(e) + t, Z0), (e, Yr(e) + t, Z1)]; m.poly(w if e > 0 else w[::-1], 'METAL', BLACK); m.w = 5
    m.w = 1; [m.cyl((x, .1, Z1 - .3), (x, Yr(x), Z1 - .3), .05, .05, 8, 'METAL', BLACK) for x in (-6.9, 5.0)]; m.bx(-6.4, -2.2, .05, .32, z1, z1 + 1.5, 'WOOD', (.5, .36, .24)); m.bx(-.7, 4.2, .05, .32, z1, z1 + 1.5, 'WOOD', (.5, .36, .24)); step(m, -2.0, -.8, -1.9, (.14, .26), z1); m.cyl((v, 0, Z1 - .15), (v, .5, Z1 - .15), .3, .3, 12, 'ROCK'); m.tube([V(v, .5 + k * .1, Z1 - .1) for k in range(0, 31, 3)], .022, 5, 'METAL', (.25, .16, .11)); f = F(m, 'f', z1); f.led(x0 + .1, x1 - .1, 2.9, .05, WARM, 40); f.lamp(-.45, 2.0); [m.bx(4.9, 7.2, .02, .09, -10.6 + k * 2.1, -8.6 + k * 2.1, 'CONCRETE', (.54, .54, .52)) for k in range(5)]; tree(m, -3.0, -.85, 2.7, .75, .06, (.46, .57, .30), 230, 4); tree(m, -6.3, -.95, 3.2, .85, .06, (.58, .25, .17), 190, 7); [leaves(m, (x, .35, -.8), (.5, .35, .38), 26, .14, (.46, .54, .34)) for x in (-4.6, -3.4, 1.0, 2.6)]; m.lights += [(-4.4, 2.9, -2.2, 14, 9, 4.4, 10, .4), (2, 2.9, -2.2, 14, 9, 4.4, 10, .4)]; F(m, 'l', x0, z1).kit('ac@4.6 vent@5.4,2.6'); F(m, 'r', x1, z1).kit('ac@4.6 meter@7.2 gas@7')
    gatepost(m, -.4, -.3, 1.25, cd, 'WOOD', '6')
put('sbmbutterfly', butterfly, 'modern', 7.4, 5.8, 'villa,garden', boxes=[(-1.1, -7.1, 5.5, 3.9, -2.5, 5), (-.4, -.3, .45, .1, -1, 1.25), (-6.9, -2, .1, .1, 0, 4.5), (5, -2, .1, .1, 0, 4.5)])

def patina(m): # round-cornered tower of weathered steel beside a white low wing with a steel gate
    lot(m, -6.0, 6.0, -12, 0, .06, 'gravel'); ru = (.52, .32, .22); block(m, -5.6, -1.4, -10.8, -2.0, .06, 8.4, 'RUST', ru, 0, fr=BLACK, f=[(-3.5, 6.0, 2.6, 1.8, ''), (-4.6, .9, .4, 4.4, 'n'), (-2.6, 3.3, 1.2, 1.6, 'n')], l=[(3, 3.4, 1.2, 1.8, 'n'), (6, 6.2, 2.4, 1.2, 'n'), (6, 1, 1.2, 1.4, 'n')], r=[(2.4, 5.4, 1.7, 2.0, '')], b=[(-3.5, .4, 2.4, 2.1), (-3.5, 5.8, 2.4, 1.6)]); f = F(m, 'f', -2.0); l = F(m, 'l', -5.6); r = F(m, 'r', -1.4)
    if not m.lod: [[s.quad(a, a + .014, .1, 8.4, .017, 'METAL', (.12, .08, .06)) for a in p] for s, p in ((f, (-3.98, -1.9)), (l, (-9.6, -7.0, -3.6)))]; [s.quad(a0, a1, y, y + .014, .018, 'METAL', (.12, .08, .06)) for s, a0, a1 in ((f, -4.2, -1.4),) for y in (2.9, 5.6)]
    block(m, -1.4, 5.6, -11.4, -4.2, .06, 3.6, 'SIDING', OFFW, 3, fr=BLACK, f=[(.4, .1, 1.1, 2.4, 'Dk'), (3.4, .15, 3.6, 2.7, '')], r=[(3, .5, 2.4, 2.2), (6, 2.2, 1.7, .6)], b=[(2, .3, 3, 2.2)], sides='fbr'); m.bx(-1.4, 5.9, 3.0, 3.16, -4.2, -2.6, 'CONCRETE', (.70, .70, .68)); spots(m, ((.4, -3.4), (3.4, -3.4), (4.8, -3.4)), 3.0); f.led(-5.5, -1.5, .12, .04, WARM, 36); m.bx(5.7, 5.85, .0, 3.0, -4.2, -2.7, 'CONCRETE', CONCR)
    m.bx(-5.9, -1.6, -2.5, 1.5, -.32, -.12, 'CONCRETE', CONCR, 0, 'd'); panels(F(m, 'f', -.12), -5.9, -1.6, .0, 1.5, 1.1, .75); [m.bx(x - .1, x + .1, -2.5, 1.75, -.34, -.10, 'METAL', BLACK) for x in (-1.4, 1.2, 5.9)]; [slats(F(m, 'f', -.22), a, b, .16, 1.62, .03, .13, .03, BLACK, 'METAL') for a, b in ((-1.25, 1.05), (1.35, 5.75))]; [m.bx(a, b, y, y + .05, -.25, -.19, 'METAL', BLACK) for a, b in ((-1.3, 1.1), (1.3, 5.8)) for y in (.12, 1.6)]; F(m, 'f', -.12).box(-2.3, -1.85, .95, 1.1, 0, .03, 'METAL', BLACK); number(F(m, 'f', -.12), -2.6, 1.0, '19', BLACK); F(m, 'f', -.12).led(-5.8, -1.7, 1.46, .05, WARM, 40); drive(m, 1.5, 5.6, -4.1, -.4); tree(m, -4.9, -1.1, 3.6, .8, .06, (.44, .57, .30), 200, 4); tree(m, -.9, -1.7, 2.8, .7, .06, (.62, .30, .20), 160, 6); m.lights.append((-3.6, 1.0, .5, 7, 4.6, 2.2, 8, .3)); F(m, 'r', 5.6, -4.2).kit('ac@4.6 meter@1 gas@6.6', 3.4); l.ac(-6.0 - .6, 0)
put('sbmpatina', patina, 'modern', 6, 6, 'villa', boxes=[(-3.5, -6.4, 2.1, 4.4, -2.5, 8.5), (2.1, -7.8, 3.5, 3.6, -2.5, 3.7), (-3.75, -.22, 2.2, .1, -2.5, 1.5), (0, -.22, 5.9, .06, 0, 1.65), (5.78, -3.4, .1, .75, 0, 3)])

# ============================================================ C) things that stand around in a suburb; origin in the middle, front to +z
SOIL = (.24, .19, .14)
def wallpiece(m): blockwall(m, -1, 1, 0, 1.6)
put('sbwall', wallpiece, 'prop', 1, .09, 'garden', 'prop', centre=True)
def wallhedge(m): blockwall(m, -1, 1, .0, .8, .075, False); hedge(m, -1, 1, -.24, .24, .87, 1.65, (.38, .50, .28), 210)
put('sbwallhedge', wallhedge, 'prop', 1, .3, 'garden', 'prop', centre=True)
def fencepiece(m): # aluminium fence on two courses of blocks; the posts stand inside the piece, so pieces join without doubles
    blockwall(m, -1, 1, 0, .4, .06, False); c = (.36, .37, .38); f = F(m, 'f', 0); [m.bx(x - .025, x + .025, .3, 1.32, -.025, .025, 'METAL', c, 0, 'd') for x in (-.5, .5)]; [m.bx(-1, 1, y, y + .04, -.018, .018, 'METAL', c) for y in (.54, 1.24)]; n = 20 if not m.lod else 8; w = .008 if not m.lod else .014; [m.bx(x - w, x + w, .58, 1.24, -.008, .008, 'METAL', c, 0, 'ud') for x in [-1 + (k + .5) * 2 / n for k in range(n)]]
put('sbfence', fencepiece, 'prop', 1, .09, 'garden', 'prop', centre=True, breaks=9)
def bamboopiece(m): # screen of bamboo canes tied with black rope
    r = dice(5); n = 26 if not m.lod else 9; w = 1 / n
    for k in range(n): x = -1 + (2 * k + 1) * w; h = 1.72 + r.uniform(-.03, .03); g = r.uniform(.82, 1.1); m.cyl((x, -.3, 0), (x, h, 0), w * .94, w * .90, 6 if not m.lod else 4, 'WOOD', (.56 * g, .47 * g, .25 * g))
    for y in (.32, .92, 1.52):
        for z in (.055, -.055): m.cyl((-1, y, z), (1, y, z), .022, .022, 6 if not m.lod else 4, 'WOOD', (.50, .41, .22), 0, False)
        m.lod == 0 and [(m.bx(x - .022, x + .022, y - .032, y + .032, -.084, .084, 'RUBBER', WHITE, 1), m.bx(x - .006, x + .006, y - .13, y - .03, .083, .09, 'RUBBER', WHITE, 1)) for x in (-.77, -.31, .15, .62)]
    m.bx(-.035, .035, -.5, 1.6, -.15, -.08, 'WOOD', OLDWOOD, 0, 'd')
put('sbbamboo', bamboopiece, 'prop', 1, .15, 'garden', 'prop', centre=True, breaks=8)
def gate(m): # two gate posts, letter box, name plate, bell, lamp and a pair of low steel wings
    for s in (-1, 1):
        x = s * .95; m.bx(x - .22, x + .22, -.8, 1.45, -.12, .12, 'SIDING', (.62, .54, .46), 5, 'd'); m.bx(x - .25, x + .25, 1.45, 1.52, -.15, .15, 'CONCRETE', (.62, .61, .58))
        a = .03 if s > 0 else -.70; f = F(m, 'f', 0); m.bx(a, a + .67, .16, .20, -.015, .015, 'METAL', BRONZE); m.bx(a, a + .67, 1.0, 1.04, -.015, .015, 'METAL', BRONZE); [m.bx(a + q * .67 / (7 if not m.lod else 4) - .009, a + q * .67 / (7 if not m.lod else 4) + .009, .20, 1.0, -.009, .009, 'METAL', BRONZE, 0, 'ud') for q in range(8 if not m.lod else 5)]
    f = F(m, 'f', .12); f.box(.79, 1.11, .98, 1.18, 0, .05, 'METAL', (.12, .12, .13)); f.box(.83, 1.07, 1.12, 1.135, .05, .058, 'METAL', (.5, .5, .5)); f.box(.80, 1.10, 1.26, 1.36, 0, .025, 'STONE', (.70, .70, .68), 1); f.box(.90, .99, .74, .88, 0, .03, 'METAL', (.72, .72, .70)); m.bx(-1.03, -.87, 1.52, 1.55, -.08, .08, 'METAL', DARK); m.bx(-1.01, -.89, 1.55, 1.76, -.06, .06, 'EMISSIVE', WARM, 60); m.bx(-1.04, -.86, 1.76, 1.80, -.09, .09, 'METAL', DARK); m.lights.append((-.95, 1.7, .35, 9, 5.6, 2.6, 7, .15))
put('sbgate', gate, 'prop', 1.2, .17, 'garden', 'prop', centre=True, boxes=[(-.95, 0, .24, .15, -.5, 1.5), (.95, 0, .24, .15, -.5, 1.5), (0, 0, .73, .03, 0, 1.05)])
def carport(m): # one-sided carport: two posts at the left, curved arms, sheets of smoky plastic
    c = (.42, .42, .42); n = 7 if not m.lod else 3; P = [(-1.45 + 2.9 * k / n, 2.18 + .30 * math.sin(pi * (.12 + .62 * k / n))) for k in range(n + 1)]
    for z in (-1.7, 1.7): m.bx(-1.42, -1.30, -.4, 2.30, z - .06, z + .06, 'METAL', c)
    for z in (-2.5, -1.7, 0, 1.7, 2.5): [m.mesh([(a, h - .07, z - .025), (a, h - .07, z + .025), (a, h, z + .025), (a, h, z - .025), (b, i - .07, z - .025), (b, i - .07, z + .025), (b, i, z + .025), (b, i, z - .025)], [(1, 5, 6, 2), (4, 0, 3, 7), (0, 4, 5, 1), (0, 1, 2, 3), (5, 4, 7, 6)], 'METAL', c) for (a, h), (b, i) in zip(P, P[1:])]
    m.w = 4
    for (a, h), (b, i) in zip(P, P[1:]): m.poly([(a, h + .012, 2.55), (b, i + .012, 2.55), (b, i + .012, -2.55), (a, h + .012, -2.55)], 'METAL', (.34, .40, .42)); m.poly([(a, h + .002, -2.55), (b, i + .002, -2.55), (b, i + .002, 2.55), (a, h + .002, 2.55)], 'METAL', (.42, .47, .48))
    m.w = 1; [m.bx(x - .03, x + .03, y - .09, y + .02, -2.6, 2.6, 'METAL', c) for x, y in (P[0], P[-1])]; F(m, 'r', -1.44).box(1.62, 1.70, 0, 2.2, -.05, 0, 'METAL', (.55, .55, .54))
put('sbcarport', carport, 'prop', 1.5, 2.6, 'garden', 'prop', centre=True, boxes=[(-1.36, -1.7, .07, .07, -.4, 2.3), (-1.36, 1.7, .07, .07, -.4, 2.3)])
def gardenshed(m): # steel shed with two sliding doors on concrete blocks
    c = (.44, .50, .44); m.bx(-.9, .9, .10, 1.86, -.45, .42, 'METAL', c, 0, 'u'); f = F(m, 'f', .42); f.box(-.82, .02, .16, 1.78, 0, .025, 'METAL', (.66, .68, .62)); f.box(-.04, .82, .16, 1.78, .025, .05, 'METAL', (.66, .68, .62)); m.mesh([(-.95, 1.86, .50), (.95, 1.86, .50), (.95, 1.86, -.50), (-.95, 1.86, -.50), (-.95, 1.98, .50), (.95, 1.98, .50), (.95, 1.92, -.50), (-.95, 1.92, -.50)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)], 'METAL', (.30, .35, .31))
    [m.bx(x - .1, x + .1, -.1, .10, z - .1, z + .1, 'CONCRETE', CON) for x in (-.78, .78) for z in (-.33, .3)]
    if not m.lod: [f.box(a, a + .012, .20, 1.74, d, d + .008, 'METAL', (.50, .52, .47)) for a, d in [(-.72 + k * .1, .025) for k in range(7)] + [(.10 + k * .1, .05) for k in range(7)]]; f.box(.02, .06, .85, 1.05, .05, .07, 'METAL', DARK); f.box(-.79, -.75, .85, 1.05, .025, .045, 'METAL', DARK); m.cyl((1.06, .0, .1), (.92, 1.35, -.05), .014, .014, 6, 'WOOD', CEDAR); m.cyl((1.075, -.02, .11), (1.045, .20, .08), .10, .03, 8, 'WOOD', (.55, .46, .22)); pot(m, -.62, .72, 1, 0, 4); pot(m, -.32, .68, .8, 0, 9); [m.cyl((.5, k * .15, .72), (.5, .16 + k * .15, .72), .10, .135, 10, 'METAL', (.46, .24, .15)) for k in range(3)]
put('sbshed', gardenshed, 'prop', .95, .5, 'garden', 'prop', centre=True, bevel=0, boxes=[(0, 0, .95, .5, -.1, 1.95)])
def cloth(m, x, y, z, w, h, kind, col): # one piece of washing hanging from y
    t = .012; b = lambda a0, a1, b0, b1: m.bx(x + a0, x + a1, y + b0, y + b1, z - t, z + t, 'SIDING', col, 6)
    if kind == 't': b(-w * .32, w * .32, -h, 0); b(-w * .55, -w * .32, -h * .42, -.02); b(w * .32, w * .55, -h * .42, -.02)
    elif kind == 'p': b(-w / 2, w / 2, -h * .3, 0); b(-w / 2, -.02, -h, -h * .3); b(.02, w / 2, -h, -h * .3)
    else: b(-w / 2, w / 2, -h, .01); m.bx(x - w / 2, x + w / 2, y - h * .8, y + .01, z - .05 - t, z - .05 + t, 'SIDING', col, 6)
def laundry(m): # washing frame with two poles
    st = (.62, .63, .63); r = dice(8)
    for x in (-1.25, 1.25): m.cyl((x, 0, 0), (x, 1.75, 0), .022, .022, 7, 'METAL', st); m.bx(x - .02, x + .02, .0, .05, -.38, .38, 'METAL', st); m.bx(x - .018, x + .018, 1.68, 1.72, -.34, .34, 'METAL', st); m.bx(x - .16, x + .16, 0, .10, -.16, .16, 'CONCRETE', CON, 0, 'd')
    for z in (-.3, .3): m.cyl((-1.5, 1.745, z), (1.5, 1.745, z), .017, .017, 7, 'METAL', (.35, .55, .68) if z > 0 else st)
    for x, w, h, k, c in ((-.95, .62, .62, 't', (.82, .82, .80)), (-.35, .40, .82, 'p', (.22, .28, .42)), (.22, .60, .60, 't', (.72, .40, .36)), (.86, .62, .80, 'o', (.80, .76, .60))): cloth(m, x, 1.725, .3, w, h, k, c)
    for x, w, h, k, c in ((-.7, .95, 1.1, 'o', (.72, .78, .84)), (.35, .34, .45, 'o', (.80, .58, .56)), (.85, .55, .60, 't', (.36, .48, .40))): cloth(m, x, 1.725, -.3, w, h, k, c)
put('sblaundry', laundry, 'prop', 1.5, .4, 'garden', 'prop', centre=True, bevel=0, boxes=[], breaks=5)
def acunit(m): f = F(m, 'f', -.25); f.ac(0, .04); [m.bx(x - .05, x + .05, -.05, .10, -.17, .17, 'CONCRETE', CON) for x in (-.28, .28)]; m.lod == 0 and m.tube([(.40, .32, -.05), (.47, .32, -.05), (.48, .20, -.12), (.48, .02, -.18)], .022, 6, 'METAL', (.76, .75, .70))
put('sbac', acunit, 'prop', .5, .19, '', 'prop', centre=True, breaks=6)
def dishmast(m): # antenna mast for roofs: comb aerial above, dish below, four stays
    m.cyl((0, 0, 0), (0, 2.2, 0), .022, .02, 7, 'GALV'); [m.cyl((0, .55, 0), (a * .42, .0, b * .42), .013, .013, 5, 'GALV') for a in (-1, 1) for b in (-1, 1)]; m.box((0, 2.08, 0), (.012, .012, .62), 'GALV'); n = 8 if not m.lod else 4; [m.box((0, 2.08, -.58 + k * 1.16 / (n - 1)), (.34 - .19 * k / (n - 1), .007, .007), 'GALV') for k in range(n)]
    c = V(.02, 1.12, .20); u = V(.93, 0, -.37); w = V(-.2, .85, -.48); ax = V(.33, .50, .80).normalized(); n = 14 if not m.lod else 8; rim = [c + ax * .06 + u * math.cos(6.283 * k / n) * .25 + w * math.sin(6.283 * k / n) * .25 for k in range(n)]; m.mesh([c - ax * .02] + rim, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], 'METAL', (.80, .80, .78)); m.tube([tuple(c - w * .22), tuple(c - w * .06 + ax * .36)], .011, 5, 'GALV'); m.box(tuple(c - w * .05 + ax * .38), (.03, .03, .04), 'METAL', (.75, .75, .73)); m.tube([(0, 1.05, 0), (.01, 1.08, .12), tuple(c)], .018, 5, 'GALV')
put('sbdish', dishmast, 'prop', .45, .62, '', 'prop', centre=True, boxes=[], bevel=0)
def play(m): # slide and swing in a sand pit with a low kerb
    m.poly([(-3.5, .03, 2.4), (3.6, .03, 2.4), (3.6, .03, -2.4), (-3.5, .03, -2.4)], 'SAND', (.62, .55, .42)); [m.bx(*q, 'WOOD', OLDWOOD) for q in ((-3.6, 3.7, -.3, .12, 2.4, 2.52), (-3.6, 3.7, -.3, .12, -2.52, -2.4), (-3.6, -3.5, -.3, .12, -2.4, 2.4), (3.6, 3.7, -.3, .12, -2.4, 2.4))]
    m.add(slide(m.lod), (-2.3, .0, -.95)); m.add(swing(m.lod, (.20, .45, .62)), (1.35, 0, 0)); 
    if not m.lod: m.cyl((-.95, .03, 1.5), (-.95, .25, 1.5), .09, .12, 9, 'METAL', (.75, .20, .15)); m.cyl((-1.3, .03, 1.75), (-1.3, .10, 1.75), .16, .03, 9, 'SAND', (.62, .55, .42))
put('sbplay', play, 'prop', 3.7, 2.52, 'garden', 'prop', centre=True, bevel=0, boxes=[(-2.3, -.9, .42, .5, 0, 2.4), (-2.3, 1, .3, 1.4, 0, 1.2), (-.45, 0, .12, .95, 0, 2.4), (3.15, 0, .12, .95, 0, 2.4)])
# Cables. sbpole: power (-.9, 0, .9) at y 10.07 and 9.27, z .145 (the upper middle one z 0); telephone (0, 7.10, .16) and (0, 6.70, .16): the same points, within .15 m in z, as `pole` in tools/make_assets.py. Wires run along z.
# sbpolelean: see LEAN below, printed as "CABLES" when the pack is built.
def insulator(m, x, y, h=.17, z=.145): k = 8 if not m.lod else 4; m.cyl((x, y, z), (x, y + h, z), .018, .018, 5, 'GALV'); m.cyl((x, y + .03, z), (x, y + h - .02, z), .055, .035, k, 'METAL', (.84, .84, .80))
def polelamp(m, y, z=1.15): # LED street lamp on an arm
    m.tube([(0, y - .35, .12), (0, y - .02, .45), (0, y, z - .25)], .024, 6 if not m.lod else 4, 'GALV'); m.bx(-.11, .11, y - .03, y + .05, z - .30, z + .30, 'METAL', (.62, .63, .63)); m.bx(-.085, .085, y - .042, y - .029, z - .24, z + .26, 'EMISSIVE', (.95, .92, .82), 90, 'u'); m.lights.append((0, y - .12, z, 24, 21, 16, 17, .25, .25, 0, -1, 0))
def utility(m): # 10 m concrete pole: two cross arms, transformer, telephone box, climbing pegs, lamp
    n = 14 if not m.lod else 7; m.w = 4; m.cyl((0, -.6, 0), (0, 9.92, 0), .175, .105, n, 'CONCRETE', (.55, .55, .53)); m.w = 1
    for y in (9.84, 9.04): m.bx(-1.05, 1.05, y - .045, y + .045, .10, .19, 'GALV'); m.bx(-.14, .14, y - .05, y + .05, -.13, .10, 'GALV'); [insulator(m, x, y + .045, .185) for x in ((-.9, .9) if y > 9.5 else (-.9, 0, .9))]; m.lod == 0 and [m.tube([(s * .62, y - .04, .14), (s * .10, y - .52, .13)], .016, 4, 'GALV') for s in (-1, 1)]
    insulator(m, 0, 9.90, .17, 0); m.w = 3
    m.cyl((.50, 7.55, 0), (.50, 8.40, 0), .29, .29, n, 'METAL', (.56, .58, .57)); m.cyl((.50, 8.40, 0), (.50, 8.46, 0), .31, .27, n, 'METAL', (.50, .52, .51)); m.w = 1; m.bx(.05, .82, 7.45, 7.54, -.10, .10, 'GALV'); [m.cyl((.50 + dx, 8.44, dz), (.50 + dx, 8.66, dz), .045, .025, 6, 'METAL', (.45, .22, .14)) for dx, dz in ((-.13, 0), (.13, .08))]; m.lod == 0 and [m.bx(.50 - .02 + math.cos(a) * .30, .50 + .02 + math.cos(a) * .30, 7.62, 8.30, math.sin(a) * .30 - .02, math.sin(a) * .30 + .02, 'METAL', (.50, .52, .51)) for a in (.6, 1.2, 1.9, 2.5, -.6, -1.2, -1.9, -2.5)]
    m.tube([(.37, 8.66, 0), (.30, 8.95, .02), (.12, 9.05, .02)], .014, 4, 'RUBBER', WHITE, 1); m.tube([(.63, 8.66, .08), (.80, 9.0, .06), (.90, 9.13, .02)], .014, 4, 'RUBBER', WHITE, 1); [m.bx(-.10, .10, y - .04, y + .04, .10, .17, 'GALV') for y in (7.1, 6.7)]; m.cyl((-.32, 6.70, .20), (.40, 6.70, .20), .075, .075, 8, 'RUBBER', WHITE, 1); m.bx(-.42, -.15, 5.7, 6.15, -.10, .12, 'METAL', (.62, .62, .59)); m.bx(-.16, -.10, 5.8, 6.05, -.04, .04, 'GALV')
    polelamp(m, 5.4); m.cyl((0, .55, 0), (0, 2.1, 0), .182, .174, n, 'METAL', (.78, .62, .06)); 
    if not m.lod: [m.cyl((0, y, 0), (0, y + .16, 0), .1835, .1830, n, 'METAL', (.06, .06, .06)) for y in (.75, 1.15, 1.55)]; [m.cyl((0, 2.7 + k * .42, 0), ((.33 if k & 1 else -.33), 2.7 + k * .42, 0), .012, .012, 5, 'GALV') for k in range(9)]; m.cyl((.14, -.2, -.12), (.12, 6.0, -.10), .03, .03, 6, 'METAL', (.62, .62, .60)); f = F(m, 'f', .17); f.box(-.09, .09, 2.35, 2.72, -.01, .015, 'METAL', (.10, .24, .50)); f.box(-.07, .07, 2.40, 2.44, .015, .02, 'METAL', (.85, .85, .83))
put('sbpole', utility, 'prop', 1.05, 1.45, '', 'prop', h=10.1, centre=True, bevel=0, boxes=[(0, 0, .18, .18, -.6, 9.9)], far=(45, 180, 600))
LEAN = math.radians(4.2)
def lean(x, y, z=0): return V(x * math.cos(LEAN) + y * math.sin(LEAN), y * math.cos(LEAN) - x * math.sin(LEAN), z)
def oldpole(m): # tarred wooden pole of the 1960s that has begun to lean to +x, held by a stay wire
    n = 12 if not m.lod else 7; q = H(m.lod); q.w = 4; q.cyl((0, -.8, 0), (0, 8.6, 0), .16, .11, n, 'WOOD', (.21, .16, .12)); q.w = 1; q.cyl((0, 8.6, 0), (0, 8.66, 0), .13, .05, n, 'GALV'); q.bx(-.85, .85, 8.12, 8.22, .10, .20, 'WOOD', (.27, .21, .16)); [insulator(q, x, 8.22, .19, .15) for x in (-.7, .7)]; q.bx(-.5, .5, 7.42, 7.50, .10, .18, 'WOOD', (.27, .21, .16)); [insulator(q, x, 7.50, .16, .14) for x in (-.4, .4)]; q.bx(-.08, .08, 6.36, 6.44, .10, .16, 'GALV')
    q.tube([(0, 4.75, .12), (0, 5.05, .40), (0, 5.02, .72)], .02, 5, 'GALV'); q.cyl((0, 5.06, .72), (0, 4.90, .72), .05, .20, 10 if not m.lod else 6, 'METAL', (.30, .40, .34)); q.cyl((0, 4.91, .72), (0, 4.80, .72), .055, .035, 8 if not m.lod else 5, 'EMISSIVE', WARM, 90)
    if not m.lod: q.bx(-.16, .16, 1.7, 2.2, .13, .15, 'METAL', (.80, .79, .72)); q.bx(-.11, .11, 1.98, 2.10, .15, .155, 'METAL', (.62, .10, .07)); q.bx(-.12, .12, 2.8, 3.2, .12, .27, 'RUST', (.42, .36, .30)); [q.cyl((0, 2.6 + k * .5, 0), ((.28 if k & 1 else -.28), 2.6 + k * .5, 0), .012, .012, 5, 'GALV') for k in range(8)]; [q.cyl((0, y, 0), (0, y + .05, 0), .162 - y * .006, .162 - y * .006, 12, 'RUST', (.40, .34, .28)) for y in (1.5, 3.4, 6.1)]
    q.v = [lean(*p) for p in q.v]; m.add(q); a = lean(0, 7.2); m.cyl(tuple(a), (-1.9, 0, 0), .010, .010, 4, 'GALV'); b = V(-1.9, 0, 0) + (a - V(-1.9, 0, 0)) * .04; e = V(-1.9, 0, 0) + (a - V(-1.9, 0, 0)) * .30; m.cyl(tuple(b), tuple(e), .035, .035, 7, 'METAL', (.78, .62, .06)); m.bx(-2.02, -1.78, -.3, .06, -.12, .12, 'CONCRETE', CON, 0, 'd'); p = lean(0, 4.75, .72); m.lights.append((p.x, p.y, p.z, 17, 10.5, 4.6, 12, .2))
put('sbpolelean', oldpole, 'prop', 2.05, .95, '', 'prop', h=8.6, centre=True, bevel=0, boxes=[(.1, 0, .22, .17, -.6, 3), (.35, 0, .3, .17, 3, 8.6)], far=(45, 180, 600))
print('CABLES sbpolelean', [tuple(round(c, 2) for c in lean(x, y, z)) for x, y, z in ((-.7, 8.41, .15), (.7, 8.41, .15), (-.4, 7.66, .14), (.4, 7.66, .14), (0, 6.40, .16))])
def parksign(m): # sign of a small car park for kei cars
    [m.cyl((x, -.4, 0), (x, 2.75, 0), .03, .03, 8 if not m.lod else 5, 'METAL', (.78, .78, .76)) for x in (-.36, .36)]; m.bx(-.45, .45, 1.95, 2.85, .03, .075, 'METAL', (.05, .20, .55)); f = F(m, 'f', .075); write(f, 'P', 0, 2.10, .60, .02, WHITE, 'METAL', 30, bold=.2); m.bx(-.45, .45, 1.42, 1.90, .03, .07, 'METAL', (.86, .72, .08)); g = F(m, 'f', .07); write(g, 'KEI 3.4M', 0, 1.67, .15, .012, BLACK); write(g, 'H 2.0M', 0, 1.47, .13, .012, BLACK); m.bx(-.45, .45, 1.10, 1.37, .03, .065, 'METAL', (.86, .86, .84)); write(F(m, 'f', .065), '24H 600', 0, 1.17, .13, .012, (.62, .06, .05)); m.lod == 0 and [m.bx(x - .15, x + .15, 0, .05, -.15, .15, 'CONCRETE', CON) for x in (-.36, .36)]
    m.bx(-.40, .40, 2.93, 2.98, .12, .20, 'METAL', DARK); m.bx(-.37, .37, 2.915, 2.929, .13, .19, 'EMISSIVE', COOL, 70, 'u'); [m.bx(x - .015, x + .015, 2.73, 2.97, .0, .13, 'METAL', DARK) for x in (-.36, .36)]; m.lights.append((0, 2.6, .5, 6, 7, 8, 6, .2))
put('sbparksign', parksign, 'prop', .47, .2, 'shop', 'prop', centre=True, bevel=0, breaks=8)
def vending(m): # white and red machine on a slab, bin for cans and bottles between wall and machine
    m.bx(-1.45, 1.1, -.3, .05, -.45, .45, 'CONCRETE', CON, 0, 'd'); vend(m, -.40, 0, 0, 0, .05); vend(m, .56, 0, 1, 0, .05); m.bx(-1.36, -.98, .06, .90, -.28, .20, 'METAL', (.10, .30, .55)); f = F(m, 'f', .20); [f.cyl((a, .70, 0), (a, .70, .012), .062, .062, 10 if not m.lod else 6, 'METAL', (.03, .03, .03)) for a in (-1.27, -1.07)]; f.box(-1.31, -1.03, .40, .54, 0, .008, 'METAL', (.85, .85, .83)); m.bx(-1.38, -.96, .90, .95, -.30, .22, 'METAL', (.75, .76, .76)); m.lights.append((.08, 1.2, .85, 9, 10, 12, 8, .5))
put('sbvending', vending, 'prop', 1.45, .45, 'shop', 'prop', centre=True)
def recycle(m): # collecting place for rubbish: steel cage with folding lid, coloured crates, blue net, board with the days
    c = (.40, .52, .46); m.bx(-1.5, 1.5, -.3, .06, -.55, .55, 'CONCRETE', CON, 0, 'd')
    for x in (-1.42, -.05): [m.bx(x - .02, x + .02, .06, 1.15, z - .02, z + .02, 'METAL', c) for z in (-.45, .40)]
    for y in (.10, .60, 1.13): [m.bx(-1.44, -.03, y - .018, y + .018, z - .018, z + .018, 'METAL', c) for z in (-.45, .40)]; [m.bx(x - .018, x + .018, y - .018, y + .018, -.45, .40, 'METAL', c) for x in (-1.42, -.05)]
    n = 18 if not m.lod else 0; [m.bx(-1.42 + 1.37 * k / n - .004, -1.42 + 1.37 * k / n + .004, .10, 1.13, z - .004, z + .004, 'METAL', c, 0, 'ud') for k in range(1, n) for z in (-.45, .40)]; [m.poly([(-1.44, 1.16, .42), (-.03, 1.16, .42), (-.03, 1.16, -.47), (-1.44, 1.16, -.47)], 'METAL', c)]
    for k, (x, y, z, w, col) in enumerate(((-1.08, .28, -.08, .27, (.82, .82, .80)), (-.48, .27, .02, .26, (.75, .80, .84)), (-.80, .62, -.12, .24, (.84, .84, .82)))): m.cyl((x, y - .22, z), (x, y + .02, z), w * .85, w, 9 if not m.lod else 6, 'SIDING', col, 6); m.cyl((x, y + .02, z), (x, y + .24, z), w, .04, 9 if not m.lod else 6, 'SIDING', col, 6)
    for k, col in enumerate(((.08, .28, .58), (.80, .62, .06), (.10, .42, .24))):
        x = .30 + k * .44; m.bx(x - .19, x + .19, .06, .40, -.38, .20, 'METAL', col, 0, 'u'); m.poly([(x - .17, .30, .18), (x + .17, .30, .18), (x + .17, .30, -.36), (x - .17, .30, -.36)], 'METAL', tuple(q * .4 for q in col)); r = dice(k, 3); m.lod == 0 and [m.cyl((x + r.uniform(-.11, .11), .31, z), (x + r.uniform(-.12, .12), r.uniform(.42, .52), z), .035, .02, 6, 'METAL', r.choice([(.20, .40, .24), (.55, .30, .12), (.75, .78, .78)])) for z in (-.28, -.16, -.04, .08)]
    m.bx(.55, 1.45, 1.05, 1.75, -.50, -.46, 'METAL', (.86, .86, .82)); [m.bx(x - .02, x + .02, .06, 1.80, -.54, -.50, 'METAL', (.6, .6, .6)) for x in (.60, 1.40)]; f = F(m, 'f', -.46); f.box(.55, 1.45, 1.58, 1.75, 0, .008, 'METAL', (.12, .42, .26)); m.lod == 0 and [f.box(.62, .62 + w, 1.12 + k * .11, 1.18 + k * .11, 0, .008, 'METAL', q) for k, (w, q) in enumerate(((.55, (.15, .3, .6)), (.70, (.65, .15, .12)), (.48, (.2, .2, .2)), (.62, (.75, .55, .08))))]
put('sbrecycle', recycle, 'prop', 1.5, .55, '', 'prop', centre=True, bevel=0, boxes=[(-.73, -.02, .72, .45, 0, 1.17), (.74, -.09, .65, .3, 0, .45)])
def watertower(m): # 22 m water tower: round tank on six legs, gallery, ladder with cage, town name, red lamps
    n = (28, 14, 8)[m.lod]; c = (.70, .76, .78); st = (.52, .58, .60); L = 6; W = lambda a, r_, y: (math.cos(a) * r_, y, math.sin(a) * r_); rr = lambda y: 3.55 - 1.0 * y / 14; an = [6.2832 * (k + .5) / L for k in range(L)]
    m.w = 6; [m.cyl(W(a, rr(-1.5), -1.5), W(a, rr(14), 14), .20, .16, (12, 7, 4)[m.lod], 'METAL', st) for a in an]; m.w = 1; m.lod < 2 and [m.cyl(W(a, rr(0), -1), W(a, rr(0), .35), .55, .45, 10 if not m.lod else 6, 'CONCRETE', CON) for a in an]
    lv = (.8, 5.2, 9.6, 13.7)
    for y in lv[1:]: [m.cyl(W(a, rr(y), y), W(b, rr(y), y), .075, .075, 7 if not m.lod else 4, 'METAL', st, 0, False) for a, b in zip(an, an[1:] + an[:1])]
    m.lod < 2 and [m.cyl(W(a, rr(y0), y0), W(b, rr(y1), y1), .028, .028, 5 if not m.lod else 3, 'METAL', st, 0, False) for y0, y1 in zip(lv, lv[1:]) for p, q in zip(an, an[1:] + an[:1]) for a, b in ((p, q), (q, p))]
    m.w = 8; m.cyl((0, 13.0, 0), (0, 14.5, 0), .7, 3.3, n, 'METAL', c); m.cyl((0, 14.5, 0), (0, 19.6, 0), 3.3, 3.3, n, 'METAL', c); m.cyl((0, 19.6, 0), (0, 21.0, 0), 3.42, .5, n, 'METAL', (.34, .50, .56)); m.w = 1; m.cyl((0, 21.0, 0), (0, 21.5, 0), .34, .34, 10 if not m.lod else 6, 'METAL', st); m.cyl((0, 21.5, 0), (0, 21.8, 0), .5, .05, 10 if not m.lod else 6, 'METAL', (.34, .50, .56)); m.cyl((0, -1, 0), (0, 13.1, 0), .32, .32, 12 if not m.lod else 6, 'METAL', st); m.w = 3; m.cyl((0, 17.2, 0), (0, 18.5, 0), 3.316, 3.316, n, 'METAL', (.20, .40, .52), 0, False); m.w = 1
    m.cyl((0, 14.42, 0), (0, 14.50, 0), 4.1, 4.1, n, 'METAL', st); m.lod < 2 and [m.cyl(W(a, 4.05, y), W(b, 4.05, y), .022, .022, 5 if not m.lod else 3, 'METAL', st, 0, False) for y in (15.05, 15.55) for a, b in [(6.2832 * k / n, 6.2832 * (k + 1) / n) for k in range(n)]]; m.lod < 2 and [m.cyl(W(a, 4.05, 14.5), W(a, 4.05, 15.55), .022, .022, 5 if not m.lod else 3, 'METAL', st, 0, False) for a in [6.2832 * k / n for k in range(n)]]; m.lod == 0 and [m.cyl(W(6.2832 * k / n, 3.31, y), W(6.2832 * (k + 1) / n, 3.31, y), .025, .025, 4, 'METAL', c, 0, False) for y in (16.2, 19.55) for k in range(n)]
    if m.lod < 2: # ladder at the front, inside the ring of legs, through a hatch in the gallery
        z0 = 3.72; [m.cyl((x, .3, z0), (x, 15.6, z0), .025, .025, 5 if not m.lod else 3, 'GALV', WHITE, 0, False) for x in (-.24, .24)]; m.lod == 0 and [m.cyl((-.24, .5 + k * .32, z0), (.24, .5 + k * .32, z0), .014, .014, 4, 'GALV', WHITE, 0, False) for k in range(47)]; m.lod == 0 and [m.tube([(math.cos(e) * .38, y, z0 + .05 + math.sin(e) * .55) for e in (.0, .6, 1.2, 1.94, 2.54, 3.14)], .012, 4, 'GALV') for y in [3 + k * .9 for k in range(13)]]; [m.cyl((x, y, z0), (x * 2, y, rr(y) * .87), .02, .02, 4, 'GALV') for x in (-.24, .24) for y in (5.2, 9.6, 13.7)]
        T = 'MIDORI-CHO'; q = H(m.lod); write(F(q, 'f', 0), T, 0, 17.45, .80, .02, (.90, .90, .86), 'METAL', 20); q.v = [V(math.sin(p.x / 3.33) * (3.33 + p.z), p.y, math.cos(p.x / 3.33) * (3.33 + p.z)) for p in q.v]; m.add(q)
        m.bx(-.9, .9, -.8, 2.3, -1.2, 1.2, 'CONCRETE', (.62, .62, .60), 0, 'd'); m.bx(-1.05, 1.05, 2.3, 2.42, -1.35, 1.35, 'CONCRETE', (.54, .54, .52)); F(m, 'f', 1.2).box(-.42, .42, .05, 2.0, 0, .04, 'METAL', (.32, .42, .44)); F(m, 'f', 1.2).lamp(.62, 1.9, COOL, real=None)
    m.cyl((0, 21.8, 0), (0, 22.0, 0), .09, .07, 8 if not m.lod else 4, 'EMISSIVE', (1, .06, .03), 160); [m.cyl(W(a, 4.05, 15.55), W(a, 4.05, 15.75), .07, .06, 6 if not m.lod else 4, 'EMISSIVE', (1, .06, .03), 120) for a in (0, 2.0944, 4.1888)]; m.lights += [(0, 2.3, 2.6, 9, 10, 11, 9, .2)]
put('sbwatertower', watertower, 'landmark', 4.1, 4.1, '', 'landmark', h=22, lods=3, centre=True, bevel=0, far=(110, 500, 6000), boxes=[(math.cos(6.2832 * (k + .5) / 6) * 3.45, math.sin(6.2832 * (k + .5) / 6) * 3.45, .5, .5, -1, 14) for k in range(6)])
def battingnet(m): # cage of netting for batting practice: back wall, two wings, roof; plate, ball basket, bat
    g = (.10, .28, .20); st = (.60, .61, .60); H1 = 3.2; k = .22 if not m.lod else .64; w = .005 if not m.lod else .012
    for x in (-3, 3): [m.cyl((x, -.5, z), (x, H1, z), .038, .038, 8 if not m.lod else 4, 'METAL', st) for z in (-1.6, 1.6)]; m.cyl((x, H1 - .03, -1.6), (x, H1 - .03, 1.6), .025, .025, 6 if not m.lod else 4, 'METAL', st, 0, False)
    [m.cyl((-3, H1 - .03, z), (3, H1 - .03, z), .025, .025, 6 if not m.lod else 4, 'METAL', st, 0, False) for z in (-1.6, 1.6)]; m.cyl((0, -.5, -1.6), (0, H1, -1.6), .038, .038, 8 if not m.lod else 4, 'METAL', st); nx, ny, nz = int(6 / k), int(H1 / k), int(3.2 / k); sag = lambda u: .16 * math.sin(pi * u)
    for i in range(1, nx): x = -3 + 6 * i / nx; m.poly([(x - w, .03, -1.58), (x + w, .03, -1.58), (x + w, H1 - .04, -1.58), (x - w, H1 - .04, -1.58)], 'METAL', g)
    for i in range(ny): y = .04 + (H1 - .08) * i / ny; m.poly([(-3, y - w, -1.575), (3, y - w, -1.575), (3, y + w, -1.575), (-3, y + w, -1.575)], 'METAL', g); [m.poly([(x, y - w, 1.6), (x, y - w, -1.6), (x, y + w, -1.6), (x, y + w, 1.6)], 'METAL', g) for x in (-2.985, 2.985)]
    for i in range(1, nz): z = -1.6 + 3.2 * i / nz; [m.poly([(x, .03, z + w), (x, .03, z - w), (x, H1 - .04, z - w), (x, H1 - .04, z + w)], 'METAL', g) for x in (-2.98, 2.98)]
    for i in range(0, nx, 2 if not m.lod else 1): x = -3 + 6 * (i + .5) / nx; d = sag((x + 3) / 6); m.poly([(x - w, H1 - .06, 1.6), (x + w, H1 - .06, 1.6), (x + w, H1 - .06 - d, 0), (x - w, H1 - .06 - d, 0)], 'METAL', g); m.poly([(x - w, H1 - .06 - d, 0), (x + w, H1 - .06 - d, 0), (x + w, H1 - .06, -1.6), (x - w, H1 - .06, -1.6)], 'METAL', g)
    m.mesh([(-.22, .02, .5), (.22, .02, .5), (.22, .02, .25), (0, .02, .04), (-.22, .02, .25)], [(0, 1, 2, 3, 4)], 'RUBBER', (.85, .85, .83)); m.bx(1.6, 1.62, 0, .5, -1.0, -.6, 'METAL', st)
    if not m.lod: m.cyl((2.2, .0, -.8), (2.2, .42, -.8), .17, .22, 10, 'METAL', (.12, .30, .58)); r = dice(6); [m.cyl((2.2 + a, .40, -.8 + b), (2.2 + a, .47, -.8 + b), .036, .022, 6, 'METAL', (.85, .84, .80)) for a, b in ((0, 0), (.1, .06), (-.1, .04), (.02, -.11), (-.05, .12))]; m.cyl((2.55, .02, -1.5), (2.45, .82, -1.52), .032, .014, 8, 'WOOD', (.62, .44, .26)); [m.cyl((x, .0, z), (x, .07, z), .036, .03, 6, 'METAL', (.85, .84, .80)) for x, z in ((-1.4, -1.2), (.7, -.9), (-.5, 1.1))]
put('sbnet', battingnet, 'prop', 3.05, 1.65, '', 'prop', centre=True, bevel=0, boxes=[(0, -1.6, 3, .05, 0, 3.2), (-3, 0, .05, 1.6, 0, 3.2), (3, 0, .05, 1.6, 0, 3.2)], breaks=12)
def drainwall(m): # 4 m of low stone wall with the covered gutter in front of it
    m.w = 4; m.bx(-2, 2, -1.2, .82, -.36, -.04, 'STONE', (.50, .49, .46), 3, 'd'); m.w = 1; r = dice(4); x = -2; k = 0
    while x < 1.99: w = min(r.uniform(.42, .72), 2 - x); w = 2 - x if 2 - x - w < .3 else w; m.bx(x + .006, x + w - .006, .815, .92 + r.uniform(-.012, .015), -.40, -.0, 'STONE', tuple(q * r.uniform(.9, 1.08) for q in (.56, .55, .51)), 0); x += w
    m.bx(-2, 2, -.6, .035, .02, .10, 'CONCRETE', (.55, .55, .53)); m.bx(-2, 2, -.6, .035, .40, .48, 'CONCRETE', (.55, .55, .53)); m.poly([(-2, -.12, .40), (2, -.12, .40), (2, -.12, .10), (-2, -.12, .10)], 'CONCRETE', (.10, .10, .09))
    for i in range(8):
        a = -2 + i * .5
        if i == 5: m.bx(a + .01, a + .49, .0, .03, .105, .125, 'GALV'); m.bx(a + .01, a + .49, .0, .03, .375, .395, 'GALV'); [m.bx(a + .02 + q * .46 / (14 if not m.lod else 6) - .004, a + .02 + q * .46 / (14 if not m.lod else 6) + .004, .002, .029, .125, .375, 'GALV') for q in range(15 if not m.lod else 7)]
        else: m.bx(a + .008, a + .492, -.05, .032 + .004 * (i % 3), .105, .395, 'CONCRETE', tuple(q * (.94 + .04 * (i % 4)) for q in (.60, .60, .58))); m.lod == 0 and [m.bx(a + e, a + e + .07, .034 + .004 * (i % 3), .042 + .004 * (i % 3), .235, .265, 'CONCRETE', (.20, .20, .19)) for e in (.03, .40)]
    [leaves(m, (x, .02, .0), (.16, .10, .07), 14, .07, (.40, .50, .26), i + 2) for i, x in enumerate((-1.5, -.3, 1.2))]; leaves(m, (.6, .93, -.2), (.34, .10, .16), 26, .07, (.40, .52, .28), 6)
put('sbdrainwall', drainwall, 'prop', 2, .48, 'garden', 'prop', centre=True, bevel=.008, boxes=[(0, -.2, 2, .18, -1, .92)])
def fieldshed(m): # farmer's shed between the rice fields: grey boards, patched with rusty sheets
    x0, x1, z0, z1 = -1.7, 1.7, -1.2, 1.2; bd = (.46, .40, .33); hf, hb = 2.5, 2.05; f = F(m, 'f', z1)
    m.w = 4; m.poly([(x0, 0, z1), (x1, 0, z1), (x1, hf, z1), (x0, hf, z1)], 'SIDING', bd, 2); m.poly([(x1, 0, z0), (x0, 0, z0), (x0, hb, z0), (x1, hb, z0)], 'RUST', (.50, .40, .33), 1); m.poly([(x1, 0, z1), (x1, 0, z0), (x1, hb, z0), (x1, hf, z1)], 'SIDING', bd, 2); m.poly([(x0, 0, z0), (x0, 0, z1), (x0, hf, z1), (x0, hb, z0)], 'RUST', (.44, .44, .42), 1); e = lambda z: hf + (z - z1) * (hf - hb) / (z1 - z0) + .04; p = [(x0 - .3, e(1.6), 1.6), (x1 + .3, e(1.6), 1.6), (x1 + .3, e(-1.45), -1.45), (x0 - .3, e(-1.45), -1.45)]; m.poly([(a, b + .05, c) for a, b, c in p], 'RUST', (.56, .40, .30), 1); m.poly(p[::-1], 'WOOD', OLDWOOD); [m.poly([p[i], p[j], (p[j][0], p[j][1] + .05, p[j][2]), (p[i][0], p[i][1] + .05, p[i][2])], 'RUST', (.40, .28, .22)) for i, j in ((0, 1), (1, 2), (2, 3), (3, 0))]; m.w = 1
    [m.bx(x - .06, x + .06, -.6, (hf if z > 0 else hb), z - .06, z + .06, 'WOOD', OLDWOOD, 0, 'd') for x in (x0, x1) for z in (z0, z1)]; [m.bx(x0 - .1, x1 + .1, -.3, .14, z - .10, z + .10, 'STONE', (.48, .47, .44), 3, 'd') for z in (z0, z1)]
    f.quad(-1.35, .05, .14, 2.05, .012, 'METAL', (.03, .03, .03)); f.box(-.70, .15, .14, 2.08, .03, .07, 'SIDING', (.36, .31, .26), 2); f.box(-1.45, 1.5, 2.08, 2.18, .0, .08, 'WOOD', OLDWOOD); f.box(.45, 1.35, .95, 1.85, .012, .03, 'RUST', (.56, .34, .24), 1); f.box(-1.48, -1.36, .14, 2.08, 0, .06, 'WOOD', OLDWOOD)
    if not m.lod: m.cyl((.62, 0, 1.62), (.50, 1.55, 1.30), .016, .016, 6, 'WOOD', CEDAR); m.bx(.56, .72, .0, .26, 1.60, 1.64, 'METAL', (.30, .30, .31)); m.cyl((.95, 0, 1.55), (.84, 1.6, 1.30), .016, .016, 6, 'WOOD', CEDAR); m.cyl((1.4, 0, 1.55), (1.4, .85, 1.55), .28, .28, 14, 'METAL', (.10, .28, .52)); crates(m, -1.0, 1.55, 2, (.18, .42, .24)); [m.bx(-.2 + k * .5, .2 + k * .5, e(.6 - k * .7) + .055, e(.6 - k * .7) + .17, .45 - k * .7, .75 - k * .7, 'ROCK', (.5, .49, .46)) for k in range(-2, 3) if abs(k) != 1]; [m.cyl((-1.95, .12 + k * .2, z), (-1.80, .12 + k * .2, z), .09, .09, 7, 'WOOD', (.50, .38, .26)) for k in range(3) for z in (-.7, -.48, -.26, -.04)]
put('sbfieldshed', fieldshed, 'prop', 1.95, 1.5, 'garden', 'prop', centre=True, bevel=0, boxes=[(0, 0, 1.76, 1.26, -.6, 2.4)])
def scarecrow(m): # old jacket on a cross of bamboo, cloth head, straw hat, tins that rattle
    st = (.66, .54, .28); bl = (.24, .32, .46); q = 9 if not m.lod else 6; m.cyl((0, -.4, 0), (0, 1.62, 0), .025, .022, 6, 'WOOD', (.52, .43, .24)); m.cyl((-.82, 1.27, 0), (.82, 1.33, 0), .02, .02, 6, 'WOOD', (.52, .43, .24)); m.cyl((0, .74, 0), (0, 1.36, 0), .25, .17, q, 'SIDING', bl, 6); m.cyl((0, 1.36, 0), (0, 1.42, 0), .17, .06, q, 'SIDING', bl, 6); [m.cyl((s * .10, 1.30, 0), (s * .66, 1.30 + s * .02, 0), .095, .085, q, 'SIDING', bl, 6) for s in (-1, 1)]; m.cyl((0, .70, 0), (0, .78, 0), .262, .256, q, 'SIDING', (.50, .16, .13), 6)
    m.cyl((0, 1.42, 0), (0, 1.52, 0), .07, .13, q, 'SIDING', (.84, .78, .66), 6); m.cyl((0, 1.52, 0), (0, 1.66, 0), .13, .12, q, 'SIDING', (.84, .78, .66), 6); m.cyl((0, 1.64, 0), (0, 1.67, 0), .33, .30, 12 if not m.lod else 7, 'WOOD', st); m.cyl((0, 1.67, 0), (0, 1.84, 0), .28, .03, 12 if not m.lod else 7, 'WOOD', st)
    if not m.lod:
        r = dice(9); [m.bx(x - .016, x + .016, 1.55, 1.58, .118, .135, 'METAL', (.05, .05, .05)) for x in (-.045, .045)]; m.bx(-.035, .035, 1.49, 1.50, .125, .138, 'METAL', (.45, .10, .08))
        for s in (-1, 1): [m.cyl((s * .64, 1.30 + s * .02, 0), (s * r.uniform(.76, .86), 1.30 + r.uniform(-.13, .10), r.uniform(-.09, .09)), .006, .003, 3, 'WOOD', st) for _ in range(12)]; m.cyl((s * .72, 1.31, 0), (s * .72, 1.02, 0), .003, .003, 3, 'WOOD', st); m.cyl((s * .72, .90, 0), (s * .72, 1.02, 0), .035, .035, 8, 'GALV')
        [m.cyl((math.cos(a) * .2, .76, math.sin(a) * .2), (math.cos(a) * r.uniform(.22, .3), r.uniform(.50, .62), math.sin(a) * r.uniform(.22, .3)), .007, .003, 3, 'WOOD', st) for a in [k * .35 for k in range(18)]]; [m.bx(-.012, .012, y, y + .024, .19 + (1.36 - y) * .10, .215 + (1.36 - y) * .10, 'METAL', (.75, .72, .64)) for y in (.90, 1.05, 1.20)]
put('sbscarecrow', scarecrow, 'prop', .85, .33, 'garden', 'prop', centre=True, bevel=0, boxes=[], breaks=3)

done()
