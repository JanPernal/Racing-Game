# Houses of four districts, each with one architecture and one palette, and what stands on their plots. Names: ho + jp old Japan, hs Heisei suburb, vi coast villas, fa farms. Rules: docs/assets.md
# Every base house is a function of its options; the letters a-f are the same house with other options: mirrored, other roof, annex, windows, plinth, shade. Place them with a near-white colour: SIDING 0, 3 and 5 (boards, render, tiles, slate, shingles) takes the wall tint.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
_o, kit.ONLY, kit.done = kit.ONLY, ['-'], lambda: None # timber, roofs and walls are the parts of trad.py and suburb.py; their own models are not built here
import trad as T, suburb as S
kit.ONLY = _o
from trad import fr, bx, qd, sweep, lathe, lin, board, body, boards, post, beam, timber, slats, lattice, paper, bays, cage, skirt, railing, deck, firewood, lantern, stonelamp, ridge, DK, BR, OLD, LT, T1, T2, SOOT, STRAW
from suburb import H, F, fit
from types import SimpleNamespace
from math import sin, cos, pi, hypot
WHITE, IRON, STONEC, LEAD = (1, 1, 1), (.022, .022, .024), (.66, .60, .50), (.20, .21, .225)
GOLD, P1 = (1, .80, .50), (10, 5.7, 2.5) # paper lantern and its light

# ------------------------------------------------------------ frame: polygon soup, mirroring, variants
class G(H):
    boxes = None
    def poly(s, pts, mat, col=WHITE, par=0, *a, **k): # the paper behind bars is amber here, not white: the golden accent also has to show by day
        if mat == 'SHOJI' and col == (.90, .82, .66): col, par = (.82, .66, .42), min(255, round(par * 2.4))
        super().poly(pts, mat, col, par, *a, **k)
    def add(s, o, off=(0, 0, 0), rot=0, sc=1):
        if not hasattr(o, 'tag'): o.tag = [(i, 1.0) for i in range(len(o.f))]; o.n = len(o.f)
        super().add(o, off, rot, sc)
def flip(m): # left and right change places; a window keeps its uv running from its own lower left corner, or the room behind it would turn inside out
    for v in m.v: v.x = -v.x
    def g(f):
        uv = f[3] and list(f[3])
        if uv and f[1] & 255 == MAT['HOUSEWIN']: t = max(u[0] for u in uv) + min(u[0] for u in uv); uv = [(t - u[0], u[1]) for u in uv]
        return (f[0][::-1], f[1], f[2], uv and uv[::-1], f[4])
    m.f = [g(f) for f in m.f]; m.lights = [(-l[0],) + tuple(l[1:9]) + ((-l[9],) + tuple(l[10:]) if len(l) > 9 else ()) for l in m.lights]; m.boxes = m.boxes and [(-b[0],) + tuple(b[1:]) for b in m.boxes]; return m
def put(name, make, kind, tags, o=None, lim=(5600, 1150, 60), lods=3, centre=False, breaks=0, far=(50, 240, 4000), weight=1.0, bevel=0):
    """make(m, o) fills m and sets m.hx, m.hz (and m.boxes); every level is cut to its limit by dropping the least visible parts."""
    if ONLY and not any(name.startswith(q) for q in ONLY): return
    o = o or SimpleNamespace(mir=0)
    def lev(l): m = G(l); make(m, o); return fit(flip(m) if o.mir else m, lim[l])
    near = lev(0); big = [near.v[i].y for f in near.f for i in f[0] if (near.v[f[0][1]] - near.v[f[0][0]]).cross(near.v[f[0][2]] - near.v[f[0][0]]).length > (.01 if centre else .09)]; h = max(big); hx, hz = near.hx, near.hz
    if not centre: SRC[name + '_0'] = near
    model(name, lambda l: near if l == 0 else lev(l), kind, hx, hz, h, lods, far, near.boxes, near.lights[:4], centre, bevel=bevel, tags=tags, weight=weight, breaks=breaks)
    v = near.v; back, front = (-hz, hz) if centre else (-2 * hz, 0); over = (-hx - min(p.x for p in v), max(p.x for p in v) - hx, max(p.z for p in v) - front, back - min(p.z for p in v)); t = [len(q[2]) // 3 for q in A.OUT[-lods:]]
    print(f"SIZE {name:12s} {2 * hx:5.1f} x {2 * hz:4.1f} x {h:4.1f}  tris {'/'.join(map(str, t)):14s} over l r f b {' '.join('%.2f' % q for q in over)}{'  <-- TOO FAR OUT' if max(over) > 1.5 else ''}")
def blend(path): # BLEND=file.blend tools/world/build.sh homes hohs saves level 0 of the houses for texturing in Blender: one named material per surface and colour, uv in metres, Z up, side by side
    names = {v: k for k, v in MAT.items()}; keep = [q[3] for q in A.OUT if q[0] in SRC]
    for i, ob in enumerate(keep):
        ob.location, ob.rotation_euler = (i % 6 * 20, -(i // 6) * 20, 0), (pi / 2, 0, 0)
        for slot, (mt, c) in zip(ob.data.materials, sorted({(f[1], tuple(round(q, 4) for q in f[2])) for f in SRC[ob.name].f})): slot.name = f"{names[mt & 255].lower()}{mt >> 8 if mt & 255 == MAT['SIDING'] else ''} {'%02x%02x%02x' % tuple(min(255, round(q ** (1 / 2.2) * 255)) for q in c)}"; slot.diffuse_color = (*c, 1); slot.use_nodes = True; slot.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*c, 1)
        w = {}; me = ob.data; uv = me.uv_layers[0].data
        for f in me.polygons: # the game stretches bricks into slates; here these roofs get metres and a material of their own
            m_ = me.materials[f.material_index]
            if m_.name.startswith(('siding5', 'slate')) and tuple(round(q, 3) for q in m_.diffuse_color[:3]) in (HSL, HSL2):
                m_.name = m_.name.replace('siding5', 'slate')
                for k in f.loop_indices: uv[k].uv = (uv[k].uv.x / .25, (uv[k].uv.y - 5) / .37)
        for f in me.polygons: a = [uv[k].uv for k in f.loop_indices]; w.setdefault(me.materials[f.material_index].name.split()[0], []).append((abs(sum(a[k - 1].x * a[k].y - a[k].x * a[k - 1].y for k in range(len(a)))) / 2, f.area))
        i or print('UV area / real area:', ', '.join(f'{k} {sum(q[0] for q in v) / sum(q[1] for q in v):.2f}' for k, v in sorted(w.items())))
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o not in keep]; bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(path), compress=True); print(len(keep), 'houses in', path)
SRC = {}
def family(name, make, kind, tags, base, *var, lo=2600, hi=4600): # d-f are drawn with fewer triangles than a-c
    for k, v in enumerate(var): q = {**dict(mir=0, seed=k * 7 + 3, k=k), **base, **v}; put(name + 'abcdef'[k], make, kind, tags + q.pop('tag', ''), SimpleNamespace(**q), (hi if k < 3 else lo, 850, 60))
def dye(c, k): return tuple(q * k for q in c) # one shade lighter or darker, same hue
def centred(m, x0, x1, D): m.hx, m.hz = (x1 - x0) / 2, D / 2
def eave(y, half, over, pitch, thick=.15, c=.2): run = half + over; t = over / run; return y + thick - run * pitch * ((1 - c) * t + c * t * t) # height of the edge of a roof of trad.roof
def gutter(m, x0, x1, y, z, wall, foot, at, col=IRON): # half-round gutter along x and its rain pipe, which leaves at x = at, bends back to the wall and runs down to foot
    if m.lod == 2: return
    m.cyl((x0, y, z), (x1, y - .02, z), .06, .06, 6, 'METAL', col)
    if m.lod == 0: m.tube([(at, y - .03, z), (at, y - .14, z), (at, y - .14 - (z - wall) * .7, wall + .08), (at, foot, wall + .08)], .042, 6, 'METAL', col); [m.box((at, q, wall + .04), (.055, .02, .06), 'METAL', col) for q in lin(foot + .3, y - .6 - (z - wall) * .7, 2)]

# ============================================================ 1) old Japan: white plaster, dark timber, grey-black tiles, golden light
PLA, PLB, PLC, TK, TB = (.82, .80, .74), (.80, .765, .68), (.76, .755, .72), (.062, .043, .033), (.105, .066, .045) # plaster: white, warm, cool; timber: near black, dark brown
def jwalls(m, o, x0, x1, z0, z1, h, sides='rbl', mid=0, win=(), low=None, cut=''): # plaster between dark posts over a skirting of upright boards. win: (side, metres behind the front or from the middle of the back, sill, width, height, kind)
    lod = m.lod; low = o.low if low is None else low; body(m, lod, x0, x1, z0, z1, h, 'SIDING', o.pl, 6, o.base, 1, (.62, .60, .56), sides=''.join(s for s in 'frbl' if s not in cut)); E = {'r': (x1, -z1, -z0), 'b': (z0, -x1, -x0), 'l': (x0, z0, z1), 'f': (z1, x0, x1)}
    for s in sides:
        p, a0, a1 = E[s]; P = fr(s, p); boards(m, P, a0, a1, o.base, low, .02 if lod < 2 else .05, o.tb)
        if lod < 2: timber(m, lod, P, a0, a1, low, h, max(2, round((a1 - a0) / 2.1) + 1), (low, h - .08) + ((mid,) if mid else ()), o.tb, .12, .045)
    for s, t, y, w, hh, k in win:
        p, a0, a1 = E[s]; a = a0 + t if s == 'r' else a1 - t if s == 'l' else (a0 + a1) / 2 + t; jwin(m, fr(s, p), a - w / 2, a + w / 2, y, y + hh, k, o)
def jwin(m, P, a0, a1, y0, y1, k, o): # l close bars before paper, g bars before glass, c plastered slits
    lod = m.lod; m.w = 3
    if k == 'c': cage(m, lod, P, a0, a1, y0, y1, o.pl)
    else:
        lattice(m, lod, P, a0, a1, y0, y1, .125, 11, .055, o.tb, 3, 'SHOJI' if k == 'l' else o.seed + int(a0 * 7 + y0) & 63)
        if lod < 2: [bx(m, P, a0 - .09, a1 + .09, *q, 0, .15, 'WOOD', o.tb) for q in ((y0 - .09, y0), (y1, y1 + .09))]
        if lod == 0: [bx(m, P, *q, y0, y1, 0, .14, 'WOOD', o.tb, 0, 'bud') for q in ((a0 - .08, a0), (a1, a1 + .08))]
    m.w = 1
def oriel(m, P, a0, a1, y0, y1, o, dep=.26, glow=16, n=2): # broad barred window standing out from the wall under its own cornice
    lod = m.lod; m.w = 3; Q = lambda a, y, d: P(a, y, d + dep - .10)
    if lod == 2: qd(m, P, a0, a1, y0, y1, .06, 'SHOJI', (.62, .50, .31), round(glow * 2), 'c'); m.w = 1; return
    [bx(m, P, a0 - .12, a1 + .12, *q, 0, dep + .07, 'WOOD', o.tb) for q in ((y0 - .13, y0), (y1, y1 + .12))]; [bx(m, P, *q, y0, y1, 0, dep, 'WOOD', o.tb, 0, 'bud') for q in ((a0 - .10, a0), (a1, a1 + .10))]
    lattice(m, lod, Q, a0, a1, y0, y1, .105, glow, 0, o.tb, 5); [post(m, lod, Q, a, y0, y1, .09, .10, o.tb) for a in lin(a0, a1, n)[1:-1]]; lod == 0 and [bx(m, P, a - .05, a + .05, y0 - .32, y0 - .13, 0, dep - .02, 'WOOD', o.tb) for a in lin(a0 + .15, a1 - .15, 2)]; m.w = 1
def jfront(m, o, P, x0, L, y1, foot=True): # ground floor front: bays of trad.py, 'pw' is plaster over a skirting
    a = x0; lod = m.lod
    for w, k, *v in L: k == 'pw' and boards(m, P, a, a + w, o.base, o.low, .02 if lod < 2 else .05, o.tb); k == 'pw' and beam(m, lod, P, a, a + w, o.low, .1, .05, o.tb); k == 'door' and foot and doorstep(m, o, a + w / 2, w * .62, P); a += w
    m.w = 3; bays(m, lod, P, x0, o.base, y1, L, o.tb, .14, o.seed); m.w = 1 # the lattices outlive rafters and ridges when triangles run out
def doorstep(m, o, a, w, P): n = 2 if o.base > .4 else 1; [bx(m, P, a - w, a + w, -.5, o.base * (n - k) / (n + 1) + .03, 0, .42 + .30 * k, 'STONE', (.75, .73, .68), 1, 'bd') for k in range(n)] if m.lod < 2 else None
def lamps(m, *at, r=.21, h=.52):
    for x, y, z in at: m.w = 6; lantern(m, m.lod, x, y, z, r, h, GOLD, 34, .14) if m.lod < 2 else None; m.w = 1; m.lights.append((x, y - .75, z + .45, *P1, 10, .22))
def troof(m, o, x0, x1, z0, z1, y, over=.85, side=.5, ax='x', th=None, pitch=None, lo=False, **k): return T.roof(m, m.lod, x0, x1, z0, z1, y, pitch or o.pitch, over, side, o.th if th is None else th, o.tile, ax, up=.12 if (o.th if th is None else th) else 0, wood=o.tb, raft=.46, caps='f', wall=('SIDING', o.pl, 6), rh=.42, rw=.18, lo=lo, **k)
JP = dict(pl=PLA, tb=TK, tile=T1, base=.35, low=1.15, pitch=.48, th=0, ann=0, up=2.7, bal=0)

def jp1(m, o): # town house along the street: tiled lean-to over the shop lattice, broad barred window above; annex: low wing with a boarded gate
    lod = m.lod; W, D, a = o.W, o.D, o.ann; x0 = -(W + a) / 2; x1 = x0 + W; h1 = o.base + 2.55; h2 = h1 + o.up; P = fr('f', 0); u0, u1, un = o.ori
    jwalls(m, o, x0, x1, -D, 0, h2, mid=h1 + .1, win=[('r', 2.2, h1 + .95, 1.1, 1.0, 'l'), ('l', 5.2, h1 + .95, 1.1, 1.0, 'l'), ('l', 2.6, 1.5, 1.2, .9, 'l'), ('b', -2, 1.3, 1.6, 1.1, 'g'), ('b', 1.8, h1 + .9, 1.8, 1.1, 'g')] + ([] if a else [('r', 5.4, 1.5, 1.2, .9, 'l')]))
    jfront(m, o, P, x0, o.front, h1 - .1); beam(m, lod, P, x0, x1, h1, .2, .1, o.tb); lod < 2 and timber(m, lod, P, x0, x1, h1 + .5, h2, [x0 + .07, x0 + u0 - .2, x0 + u1 + .2, x1 - .07], (h2 - .1,), o.tb, .14, .05)
    oriel(m, P, x0 + u0, x0 + u1, h1 + .92, h2 - .42, o, n=un)
    for s0, w, k in o.sm: jwin(m, P, x0 + s0, x0 + s0 + w, h1 + 1.05, h2 - .55, k, o)
    skirt(m, lod, x0, x1, -D, 0, h1 + .56, 1.12, .47, 'f', o.tile, wood=o.tb, raft=.46); troof(m, o, x0, x1, -D, 0, h2); y = eave(h2, D / 2, .85, o.pitch); gutter(m, x0 - .4, x1 + .4, y - .06, .92, 0, h1 + .62, x1 - .1); gutter(m, x0, x1, h1 + .02, 1.18, 0, .1, x1 - .1)
    if o.bal: railing(m, lod, P, x0 + u0 - .2, x0 + u1 + .2, h1 + .62, .55, .62, o.tb, .16)
    if a: jwalls(m, o, x1, x1 + a, -D + 2, -1.0, 2.75, 'rb', win=[('r', 2.4, 1.4, 1.0, .8, 'l')], cut='l'); Q = fr('f', -1.0); bays(m, lod, Q, x1, .06, 2.45, [(a, 'amado', o.tb)], o.tb); beam(m, lod, Q, x1, x1 + a, 2.55, .2, .08, o.tb); troof(m, o, x1 + .02, x1 + a, -D + 2, -1.0, 2.75, .8, .4, th=0, pitch=.42, lo=True)
    d = x0; at = [(d := d + q[0]) - q[0] * .5 for q in o.front]; q = [k for k, b in enumerate(o.front) if b[1] == 'door'][0]; e = at[q] + o.front[q][0] / 2 * (1 if q < len(at) - 1 else -1); lamps(m, (e, h1 - .18, .72)); centred(m, x0, x1 + a, D)
    m.boxes = [((x0 + x1) / 2, -D / 2, W / 2, D / 2, -2.5, h2 + 1)] + ([(x1 + a / 2, -D / 2 - .5 + .0, a / 2, D / 2 - 1.5, -2.5, 3)] if a else [])
family('hojp1', jp1, 'trad', 'jp', dict(JP, W=8.2, D=8.4, front=[(3.7, 'koshi', 17), (2.0, 'door', 20), (2.5, 'pw')], ori=(.45, 4.6, 2), sm=[(5.6, 1.7, 'c')]),
    dict(), dict(mir=1, ann=2.7, tile=T2, tb=TB, pl=PLB, front=[(2.1, 'pw'), (2.0, 'door', 20), (4.1, 'koshi', 17)], ori=(3.6, 7.6, 2), sm=[(.7, 1.5, 'l')], base=.5, tag=',large'),
    dict(W=7.2, pitch=.56, front=[(1.9, 'door', 20), (5.3, 'koshi', 15)], ori=(1.0, 6.2, 3), sm=[], up=2.5, pl=PLC, tag=',small'), dict(mir=1, th=.42, D=9.0, tb=TB, front=[(2.2, 'pw'), (3.6, 'koshi', 17), (2.4, 'door', 20)], ori=(.6, 3.4, 2), sm=[(4.7, 2.6, 'l')], base=.45),
    dict(ann=3.0, up=2.2, pitch=.44, tile=T2, front=[(2.0, 'door', 20), (3.2, 'lat', 16), (3.0, 'pw')], ori=(4.6, 7.6, 2), sm=[(.8, 2.6, 'c')], pl=PLB, tag=',large'), dict(W=7.8, bal=1, up=2.9, front=[(4.0, 'lat', 16), (1.9, 'door', 20), (1.9, 'pw')], ori=(1.2, 6.6, 3), sm=[], tb=TB), lo=3400, hi=5000)

def jp2(m, o): # gable to the street: timber frame in the gable, barred window or gallery above a tiled lean-to; annex: lean-to along the side
    lod = m.lod; W, D, a = o.W, o.D, o.ann; x0 = -(W + a) / 2; x1 = x0 + W; c = (x0 + x1) / 2; h1 = o.base + 2.55; h2 = h1 + o.up; P = fr('f', 0); u = o.ow / 2
    jwalls(m, o, x0, x1, -D, 0, h2, mid=h1 + .1, win=[('r', 2.4, h1 + .8, 1.3, 1.0, 'l'), ('r', 6.4, h1 + .8, 1.3, 1.0, 'l'), ('l', 3.2, h1 + .8, 1.3, 1.0, 'l'), ('l', 3.0, 1.4, 1.3, .9, 'l'), ('l', 7.0, 1.4, 1.0, .9, 'g'), ('b', -1.4, 1.3, 1.5, 1.1, 'g'), ('b', 1.2, h1 + .9, 1.6, 1.1, 'g')] + ([] if a else [('r', 3.2, 1.4, 1.3, .9, 'l')]))
    jfront(m, o, P, x0, o.front, h1 - .1); beam(m, lod, P, x0, x1, h1, .2, .1, o.tb); lod < 2 and timber(m, lod, P, x0, x1, h1 + .5, h2, [x0 + .07, c - u - .22, c + u + .22, x1 - .07], (), o.tb, .14, .05); beam(m, lod, P, x0, x1, h2 - .06, .22, .09, o.tb)
    if o.bal: paper(m, lod, P, c - u, c + u, h1 + .72, h2 - .45, round(o.ow / .85), 34, .3, .02, o.tb, (.80, .64, .40)); railing(m, lod, P, c - u - .3, c + u + .3, h1 + .66, .72, .70, o.tb, .14)
    else: oriel(m, P, c - u, c + u, h1 + .92, h2 - .42, o, n=o.on)
    skirt(m, lod, x0, x1, -D, 0, h1 + .56, 1.12, .47, 'f', o.tile, wood=o.tb, raft=.46); top, gy, _ = troof(m, o, x0, x1, -D, 0, h2, .75, .8, 'z')
    if lod < 2 and not o.th: H_ = W / 2 * o.pitch; [post(m, lod, P, c + q * W / 4, h2, h2 + H_ * (1 - abs(q) / 2) - .12, .13, .05, o.tb) for q in (-1, 0, 1)]; beam(m, lod, P, c - W / 4 - .2, c + W / 4 + .2, h2 + H_ * .46, .12, .07, o.tb)
    gutter(m, x0, x1, h1 + .02, 1.18, 0, .1, x1 - .1)
    if a: jwalls(m, o, x1, x1 + a, -D + 1.2, -1.6, 2.5, 'rfb', win=[('f', 0, 1.35, a * .45, .8, 'l')] if a < 2.4 else [], cut='l'); a >= 2.4 and bays(m, lod, fr('f', -1.6), x1, .06, 2.3, [(a, 'amado', o.tb)], o.tb); Q = T.Slope(fr('r', x1 + a + .5), a + .5, 2.5, .95, lambda t: 1.3, lambda t: D - .9, 0); Q.sheet(m, [0, 1], [0, 1], 'KAWARA', o.tile, 1); lod < 2 and Q.eave(m, lod, [0, 1], 'KAWARA', o.tile, .14, o.tb, 1, .6, False, under=.5); [m.poly([(x1 + a, 2.45, z), (x1, 2.45, z), (x1, 3.38, z)][::k], 'SIDING', o.pl, 6) for z, k in ((-1.6, 1), (-D + 1.2, -1))]
    e = x0; q = [k for k, b in enumerate(o.front) if b[1] == 'door'][0]; e += sum(b[0] for b in o.front[:q + (q < len(o.front) - 1)]); lamps(m, (e, h1 - .18, .72)); centred(m, x0, x1 + a, D); m.boxes = [(c, -D / 2, W / 2, D / 2, -2.5, h2 + 1)] + ([(x1 + a / 2, -D / 2 - .2, a / 2, D / 2 - 1.4, -2.5, 2.9)] if a else [])
family('hojp2', jp2, 'trad', 'jp', dict(JP, W=6.6, D=9.6, front=[(3.0, 'koshi', 17), (1.9, 'door', 20), (1.7, 'pw')], ow=3.6, on=2, tile=T2, tag=',small'),
    dict(), dict(mir=1, bal=1, up=2.9, tb=TB, pl=PLB, pitch=.54, front=[(1.9, 'door', 20), (4.7, 'koshi', 15)]), dict(ann=2.0, th=.5, W=7.0, tile=T1, front=[(2.0, 'pw'), (1.9, 'door', 20), (3.1, 'koshi', 17)], ow=4.2, on=3, tag=''),
    dict(mir=1, ann=2.8, pl=PLC, base=.5, ow=2.8, tag='', D=9.0), dict(W=6.0, up=2.35, pitch=.60, pl=PLB, front=[(4.0, 'lat', 16), (2.0, 'door', 20)], ow=3.0), dict(mir=1, th=.42, bal=1, up=2.8, W=7.2, tb=TB, tile=T1, front=[(1.5, 'pw'), (2.0, 'door', 20), (3.7, 'koshi', 17)], ow=4.4, tag=''), lo=3400, hi=5000)

def jp3(m, o): # one storey under a wide hipped roof with gables, entrance hall with its own gable, veranda with paper screens
    lod = m.lod; W, D, a, e = o.W, o.D, o.ann, 1.5; x0 = -(W + a) / 2; x1 = x0 + W; h = o.base + 2.75; z = -e; P = fr('f', z); w = o.pw; p0 = x0 + o.px; p1 = p0 + w
    jwalls(m, o, x0, x1, z - D, z, h, mid=2.55, win=[('r', 2.0, 1.3, 1.5, 1.0, 'l'), ('r', 5.4, 1.3, 1.1, 1.0, 'l'), ('l', 2.0, 1.3, 1.5, 1.0, 'l'), ('l', 5.2, 1.3, 1.3, 1.0, 'g'), ('b', -2.6, 1.1, 1.9, 1.2, 'g'), ('b', 2.4, 1.1, 1.9, 1.2, 'g')][1 if a else 0:])
    for b0, L in ((x0, o.lf), (p1, o.rt)):
        if not L: continue
        b1 = b0 + sum(q[0] for q in L); bays(m, lod, P, b0, o.base + .05, h - .35, L, o.tb, .14, o.seed); beam(m, lod, P, b0, b1, h - .28, .18, .09, o.tb)
        if any(q[1] in ('shoji', 'glass') for q in L): deck(m, lod, P, b0 + .05, b1 - .05, o.base + .05, 1.05, (.17, .115, .08))
        for q in L: q[1] == 'pw' and (boards(m, P, b0, b0 + q[0], o.base, o.low, .02 if lod < 2 else .05, o.tb), beam(m, lod, P, b0, b0 + q[0], o.low, .1, .05, o.tb)); b0 += q[0]
    troof(m, o, x0, x1, z - D, z, h, 1.15, th=o.th, double=False)
    Q = fr('f', 0); hp = 2.6 + o.base - .1; jwalls(m, o, p0, p1, z - .2, 0, hp, 'rl', cut='b', low=o.base + .8); jfront(m, o, Q, p0, [(w * .2, 'pw'), (w * .6, 'door', 20), (w * .2, 'pw')] if w > 2.8 else [(w, 'door', 20)], hp - .12); beam(m, lod, Q, p0, p1, hp - .04, .2, .09, o.tb); troof(m, o, p0, p1, z - 2.6, 0, hp, .55, .75, 'z', 0, .56, lo=True); lod < 2 and post(m, lod, Q, (p0 + p1) / 2, hp, hp + w * .28 - .1, .14, .05, o.tb)
    lamps(m, (p0 + .35, hp - .25, .55), (p1 - .35, hp - .25, .55)); m.lights = m.lights[:1]
    if a: jwalls(m, o, x1, x1 + a, z - D + 1, z - .9, 2.5, 'rfb', win=[('f', 0, 1.2, a * .5, 1.0, 'l'), ('r', 2.5, 1.3, 1.2, .9, 'l')], cut='l'); troof(m, o, x1 + .02, x1 + a, z - D + 1, z - .9, 2.5, .7, .45, th=0, pitch=.42, lo=True)
    centred(m, x0, x1 + a, D + e); m.boxes = [((x0 + x1) / 2, z - D / 2, W / 2, D / 2, -2.5, h + 1), ((p0 + p1) / 2, z / 2, w / 2, e / 2, -2.5, 3)] + ([(x1 + a / 2, z - D / 2 - .05, a / 2, D / 2 - .95, -2.5, 3)] if a else [])
sh = lambda w: (w, 'shoji', 34)
family('hojp3', jp3, 'trad', 'jp', dict(JP, W=11, D=7.4, base=.5, low=1.25, pitch=.52, th=.5, pw=3.0, px=1.7, lf=[(1.7, 'pw')], rt=[sh(3.2), sh(3.1)]),
    dict(), dict(mir=1, W=9.6, th=0, pitch=.58, tile=T2, lf=[(1.4, 'pw')], px=1.4, rt=[sh(3.6), (1.6, 'pw')], tag=',small'), dict(ann=3.2, tb=TB, pl=PLB, px=6.4, lf=[(2.4, 'glass'), sh(4.0)], rt=[(1.6, 'pw')], tag=',large'),
    dict(mir=1, W=12, D=8, px=4.5, lf=[(4.5, 'lat', 16)], rt=[sh(4.5)], pitch=.48, pl=PLC, tag=',large'), dict(W=9.2, px=0, pw=2.2, lf=[], rt=[(3.4, 'glass'), (3.6, 'koshi', 15)], tile=T2, base=.35, tb=TB, tag=',small'), dict(mir=1, th=1, W=10.4, px=1.5, lf=[(1.5, 'pw')], rt=[(2.9, 'lat', 16), sh(3.0)], ann=2.4, tag=',large'), lo=3400, hi=5000)

def jp4(m, o): # corner roofs: main house with a tiled lean-to around two sides, beside it a white storehouse with plastered slits
    lod = m.lod; W, D, a, A_ = o.W, o.D, o.ann, o.ka; x0 = -(W + a) / 2; x1 = x0 + W; h1 = o.base + 2.6; h2 = h1 + o.up; P = fr('f', 0); u0, u1, un = o.ori; e = x1 + a; hk = o.hk; zk = -o.zk
    jwalls(m, o, x0, x1, -D, 0, h2, mid=h1 + .1, win=[('l', 2.2, h1 + .9, 1.5, 1.05, 'l'), ('l', 5.6, h1 + .9, 1.1, 1.05, 'l'), ('l', 2.4, 1.35, 1.8, 1.0, 'l'), ('l', 5.6, 1.35, 1.1, 1.0, 'l'), ('b', -1.5, 1.2, 1.7, 1.2, 'g'), ('b', 1.2, h1 + .9, 1.7, 1.1, 'g'), ('r', 2.4, h1 + .9, 1.2, 1.05, 'l')][:7 if hk < h1 + .5 else 6])
    jfront(m, o, P, x0, o.front, h1 - .1); beam(m, lod, P, x0, x1, h1, .2, .1, o.tb); lod < 2 and timber(m, lod, P, x0, x1, h1 + .5, h2, [x0 + .07, x0 + u0 - .22, x0 + u1 + .22, x1 - .07], (h2 - .1,), o.tb, .14, .05); oriel(m, P, x0 + u0, x0 + u1, h1 + .92, h2 - .42, o, n=un)
    skirt(m, lod, x0, x1, -D, 0, h1 + .56, 1.0, .44, 'lf', o.tile, wood=o.tb, raft=.5); troof(m, o, x0, x1, -D, 0, h2, .8, .5, o.ax)
    k = SimpleNamespace(**{**vars(o), 'low': o.kl}); jwalls(m, k, x1, e, -D + 1, zk, hk, 'fr' if o.ax != 'k' else 'r', cut='l', low=o.kl, win=[('r', 2.2, hk - 1.5, 1.2, .8, 'c'), ('r', 5, hk - 1.5, 1.2, .8, 'c')]) if A_ == 't' else body(m, lod, x1, e, -D + 1, zk, hk, 'SIDING', o.pl, 6, o.base, 1, (.62, .60, .56), 'frb'); K = fr('f', zk); c = (x1 + e) / 2
    if A_ != 't': [boards(m, fr(s, q), a0, a1, o.base, o.kl, .02 if lod < 2 else .05, o.tb) for s, q, a0, a1 in (('f', zk, x1, e), ('r', e, -zk, D - 1), ('b', -D + 1, -e, -x1))]; [jwin(m, fr('r', e), t - .6, t + .6, hk - 1.5, hk - .75, 'c', o) for t in (-zk + 2, -zk + 4.6)]
    jwin(m, K, c - a * .24, c + a * .24, hk - 1.5, hk - .7, 'c', o); lod < 2 and beam(m, lod, K, x1, e, hk - .3, .12, .06, o.tb if A_ == 't' else o.pl); troof(m, o, x1 + .02, e, -D + 1, zk, hk, .65, .55, o.kx, th=0, pitch=.50, lo=True)
    if o.kd: bays(m, lod, K, c - .95, o.base, 2.2, [(1.9, 'amado', o.tb)], o.tb)
    q = [i for i, b in enumerate(o.front) if b[1] == 'door'][0]; lamps(m, (x0 + sum(b[0] for b in o.front[:q + (q < len(o.front) - 1)]), h1 - .18, .68)); centred(m, x0, e, D); m.boxes = [((x0 + x1) / 2, -D / 2, W / 2, D / 2, -2.5, h2 + 1), (c, (zk - D + 1) / 2, a / 2, (D - 1 + zk) / 2, -2.5, hk + .6)]
family('hojp4', jp4, 'trad', 'jp', dict(JP, W=6.8, D=8.6, th=.45, ann=4.0, ka='k', hk=4.6, zk=.5, kl=1.3, kx='z', kd=0, ax='x', front=[(2.9, 'koshi', 17), (1.9, 'door', 20), (2.0, 'pw')], ori=(1.0, 4.8, 2), tag=',large'),
    dict(), dict(mir=1, kx='x', hk=3.9, zk=1.2, kd=1, tile=T2, th=0, pitch=.54, ori=(3.0, 6.2, 2)), dict(ax='z', ann=3.4, hk=5.2, pl=PLB, tb=TB, W=6.4, front=[(1.8, 'door', 20), (4.6, 'koshi', 15)], ori=(1.4, 5.0, 2)),
    dict(mir=1, ka='t', hk=3.1, ann=4.6, kx='x', zk=.9, tile=T2, front=[(2.1, 'pw'), (2.0, 'door', 20), (2.7, 'lat', 16)]), dict(ann=3.6, kd=1, hk=4.2, pl=PLC, base=.5, up=2.4, ori=(2.6, 6.0, 2)), dict(mir=1, th=1, ax='x', kx='z', hk=4.9, kl=2.0, tb=TB, D=8, ori=(.8, 5.6, 3)), lo=3400, hi=5000)

# ============================================================ walls with real openings for the two western styles, and shared roof parts
def pane(f, a0, a1, y0, y1, d, seed): w = max(.3, min(3.1, round(a1 - a0, 1))); h = round(y1 - y0, 1); f.quad(a0, a1, y0, y1, d, 'HOUSEWIN', WHITE, housewin(round(2 * w, 1), h, seed & 63), [(0, 0), (w, 0), (w, h), (0, h)]) # half of a double window: the shader's middle bar falls outside
class W(F): # styles: W white sash under a stone lintel, w the same without one, C dark metal glazing, K dark timber casement; digits: panes side by side (C); D front door, G garage door, N empty
    def win(s, a, y, w, h, sty='', fr=None, rec=.10, back=None):
        m = s.m; lod = m.lod; a0, a1, y1 = a - w / 2, a + w / 2, y + h; sd = int(abs(a * 13.7 + y * 7.3 + s.pos * 5.1 + ord(s.side))) + getattr(m, 'seed', 0) * 11; z = -rec if lod == 0 else .045; m.w = 3
        if sty == 'N': m.w = 1; return
        if sty[0] in 'DG': (frontdoor if sty[0] == 'D' else garage)(s, a0, a1, y, y1, z, sty); m.w = 1; return
        if lod == 2: s.quad(a0, a1, y, y1, .04, 'HOUSEWIN', WHITE, housewin(min(6.2, round(w, 1)), round(h, 1), sd & 63), 1); m.w = 1; return
        c = {'C': FRAME, 'K': BR}.get(sty[0], SASH); mat = 'METAL' if sty[0] == 'C' else 'WOOD'; n = int(sty[1:] or 1); t = .05 if sty[0] == 'C' else .06
        for k in range(n): pane(s, a0 + w * k / n, a0 + w * (k + 1) / n, y, y1, z, sd + (k if n < 3 else 0))
        if sty[0] == 'C' and n > 1 and h > 1: [s.quad(p, p + q, y + .02, y1 - .03, z + .008, 'SIDING', (.50, .45, .37), 6) for q in ((.42, .34, .26)[sd % 3],) for p in ((a0 + t, a1 - t - q) if sd % 5 else (a0 + t,))] # drawn curtains
        E = [(a0, a0 + t, y, y1), (a1 - t, a1, y, y1), (a0 + t, a1 - t, y1 - t, y1), (a0 + t, a1 - t, y, y + t)] + [(a0 + w * k / n - t / 2, a0 + w * k / n + t / 2, y + t, y1 - t) for k in range(1, n)]
        if sty[0] in 'Ww': ym = y + h * .5; E += [(a0 + t, a1 - t, ym - .025, ym + .025)]; g = max(1, round(w / .36)); E += [(q - .012, q + .012, p0, p1) for q in lin(a0 + t, a1 - t, g)[1:-1] for p0, p1 in ((y + t, ym - .025), (ym + .025, y1 - t))] if lod == 0 else []
        if sty[0] == 'K': g = max(2, round(w / .5)); E += [(q - .02, q + .02, y + t, y1 - t) for q in lin(a0, a1, g)[1:-1]] + [(a0 + t, a1 - t, y + h * .55, y + h * .55 + .03)]
        for p0, p1, q0, q1 in E:
            if lod: s.quad(p0, p1, q0, q1, z + .02, mat, c)
            else: s.box(p0, p1, q0, q1, z, z + (.05 if p1 - p0 > .03 or q1 - q0 > .06 else .025), mat, c, 0, 'b' if p1 - p0 > .03 else 'bud')
        if sty[0] == 'W':
            if lod: s.quad(a0 - .12, a1 + .12, y1, y1 + .22, .03, 'SIDING', STONEC, 6); s.quad(a0 - .08, a1 + .08, y - .1, y, .05, 'SIDING', STONEC, 6)
            else: s.m.mesh([s.P(*q) for q in ((a0 - .02, y1, .03), (a1 + .02, y1, .03), (a1 + .14, y1 + .23, .03), (a0 - .14, y1 + .23, .03), (a0 - .02, y1, 0), (a1 + .02, y1, 0), (a1 + .14, y1 + .23, 0), (a0 - .14, y1 + .23, 0))], [(0, 1, 2, 3), (4, 5, 1, 0), (3, 2, 6, 7), (4, 0, 3, 7), (1, 5, 6, 2)], 'SIDING', STONEC, 6, False); s.box(a - .09, a + .09, y1 - .02, y1 + .27, .03, .06, 'SIDING', STONEC, 6); s.box(a0 - .10, a1 + .10, y - .10, y, -.02, .09, 'SIDING', STONEC, 6)
        elif lod == 0: s.box(a0 - .03, a1 + .03, y - .05, y - .001, -.02, .06, mat if sty[0] != 'w' else 'SIDING', c, 6 if sty[0] == 'w' else 0)
        m.w = 1
class Pl(W): # the same wall standing on any line from p0 to p1 (x, z), seen with p0 on the left
    def __init__(s, m, p0, p1): s.m, s.side, s.pos, s.z1 = m, 'f', p0[0] + p0[1], 0; d = V(p1[0] - p0[0], 0, p1[1] - p0[1]); s.L = d.length; s.u = d.normalized(); s.n = V(-s.u.z, 0, s.u.x); s.o = V(p0[0], 0, p0[1])
    def P(s, a, y, d): return s.o + s.u * a + s.n * d + V(0, y, 0)
def walls(m, x0, x1, z0, z1, y0, y1, skin, sides='fblr', cls=W, rec=.10, **w): # f and b openings by x, l and r by the depth behind z1
    if m.lod == 2 and y0 < .8: y0 = -2.5
    for c, pos in (('f', z1), ('b', z0), ('l', x0), ('r', x1)):
        if c in sides: s = cls(m, c, pos, z1); a0, a1 = sorted((s.at((x0, 0, z0)), s.at((x1, 0, z1)))); s.wall(a0, a1, y0, y1, *(*skin, 0)[:3], [(s.t(q[0]),) + tuple(q[1:]) for q in w.get(c, ())], None, rec)
def frontdoor(s, a0, a1, y, y1, z, sty): # panelled door, fanlight above it
    m = s.m; c = m.door; yt = y + 2.05 if y1 - y > 2.25 else y1; s.quad(a0, a1, y, yt, z, *(('SIDING', c, 2) if c == CEDAR else ('METAL', c)))
    if yt < y1: pane(s, a0, a1, yt + .04, y1, z, 3)
    if m.lod: return
    [s.box(p, p + .05, y, y1, z, z + .06, 'WOOD', SASH if m.door != CEDAR else FRAME, 0, 'bud') for p in (a0, a1 - .05)]; s.box(a0, a1, yt, yt + .06, z, z + .06, 'WOOD', SASH if m.door != CEDAR else FRAME); w = a1 - a0
    if m.door == CEDAR: s.box(a1 - .20, a1 - .17, y + .5, y + 1.6, z + .02, z + .06, 'GALV'); return
    [s.box(a0 + .13 + (w - .2) / 2 * i, a0 + .13 + (w - .2) / 2 * i + (w - .32) / 2, y + q0, y + q1, z, z + .022, 'METAL', tuple(q * 1.25 for q in c)) for i in (0, 1) for q0, q1 in ((.18, .78), (.95, 1.92))]; s.box(a0 + w / 2 - .11, a0 + w / 2 + .11, y + .84, y + .89, z, z + .025, 'METAL', (.62, .46, .18)); s.box(a1 - .17, a1 - .12, y + 1.0, y + 1.05, z, z + .06, 'METAL', (.62, .46, .18))
def garage(s, a0, a1, y, y1, z, sty): # sectional door
    c = CEDAR if 'c' in sty else (.16, .165, .17); s.quad(a0, a1, y, y1, z, 'SIDING' if 'c' in sty else 'METAL', c, 2 if 'c' in sty else 0)
    if m0(s): [s.box(a0, a1, q, q + .02, z, z + .012, 'METAL', tuple(k * .4 for k in c)) for q in lin(y, y1, 4)[1:-1]]; [s.box(*q, z, z + .05, 'METAL', FRAME) for q in ((a0, a0 + .06, y, y1), (a1 - .06, a1, y, y1), (a0, a1, y1 - .06, y1))]
def m0(s): return s.m.lod == 0
def shingle(m, i, su=.7, sv=.27): # turns plain tiles drawn since face i into slates or wooden shingles: running bond stretched to .33 x .25 m; the offset keeps the wall shader's dirty foot away
    for k in range(i, len(m.f)):
        f = m.f[k]
        if f[1] == MAT['KAWARA'] and f[3]: m.f[k] = (f[0], MAT['SIDING'] | 5 << 8, f[2], [(u * su, v * sv + 5) for u, v in f[3]], f[4])
def sroof(m, *a, **k): i = len(m.f); S.roof(m, *a, kind='slate', **k); shingle(m, i)
def rake(m, x0, x1, pts, lo, hi, mat, col, par=0): # beam x0..x1 wide following points (z, y) from front to back: fire walls, copings, barge boards
    q = [(z, y + hi) for z, y in pts] + [(z, y + lo) for z, y in pts[::-1]]; n = len(pts)
    for k in range(n - 1):
        for s, x in ((1, x1), (-1, x0)): m.poly([V(x, *(q[i][1], q[i][0])) for i in ((2 * n - 1 - k, 2 * n - 2 - k, k + 1, k) if s > 0 else (2 * n - 2 - k, 2 * n - 1 - k, k, k + 1))], mat, col, par)
        m.lod < 2 and m.poly([(x0, q[k][1], q[k][0]), (x1, q[k][1], q[k][0]), (x1, q[k + 1][1], q[k + 1][0]), (x0, q[k + 1][1], q[k + 1][0])], mat, col, par)
    if m.lod < 2: e = 2 * n - 1; m.poly([(x0, q[e][1], q[e][0]), (x1, q[e][1], q[e][0]), (x1, q[0][1], q[0][0]), (x0, q[0][1], q[0][0])], mat, col, par); m.poly([(x1, q[n][1], q[n][0]), (x0, q[n][1], q[n][0]), (x0, q[n - 1][1], q[n - 1][0]), (x1, q[n - 1][1], q[n - 1][0])], mat, col, par)

SASH, FRAME, CEDAR = (.78, .77, .73), (.030, .031, .034), (.33, .165, .080)
# ============================================================ 3) coast villas: off-white render, warm cedar, charcoal frames, sandstone, low shingle or mono-pitch roofs
REN, REN2, REN3, SHG, SHG2, SSTONE, PAVE = (.76, .72, .63), (.72, .67, .57), (.78, .75, .68), (.30, .235, .185), (.255, .215, .18), (1, .86, .62), (1, .92, .78)
SK = dict(r=lambda o: ('SIDING', o.re, 6), c=lambda o: ('SIDING', o.ce, 2), s=lambda o: ('STONE', SSTONE, 3))
def croof(m, x0, x1, z0, z1, y, prof, skin, o, axis='x', ov=.6, og=.5, th=.20, top=None, edge=None): # og: overhang at the left and right (back and front) end; roof drawn out along an axis over a profile [(0 front or right .. 1 back or left, height)], with the wall between its underside and y
    T_ = (lambda s, t, h: V(s, h, t)) if axis == 'x' else (lambda s, t, h: V(t, h, -s)); s0, s1, t1, t0 = (x0, x1, z1, z0) if axis == 'x' else (-z1, -z0, x1, x0); top = top or ('shingle', o.sh); edge = edge or o.ed; ga, gb = og if isinstance(og, tuple) else (og, og)
    p = [(t1 + (t0 - t1) * f, y + h) for f, h in prof]; q = [*p]; k0 = (p[1][1] - p[0][1]) / (p[1][0] - p[0][0]); k1 = (p[-1][1] - p[-2][1]) / (p[-1][0] - p[-2][0]); q[0] = (t1 + ov, p[0][1] + ov * k0); q[-1] = (t0 - ov, p[-1][1] - ov * k1); v = 0
    for i, ((ta, ya), (tb, yb)) in enumerate(zip(q, q[1:])):
        c = [T_(s0 - ga, ta, ya + th), T_(s1 + gb, ta, ya + th), T_(s1 + gb, tb, yb + th), T_(s0 - ga, tb, yb + th)]; g = hypot(ta - tb, yb - ya); w = s1 - s0 + ga + gb; d = V(0, -th, 0); m.w = 4; up = yb >= ya
        if top[0] == 'shingle': m.poly(c, 'SIDING', top[1], 5, [(u * .8, r * .30 + 5) for u, r in ((0, 0 if up else g), (w, 0 if up else g), (w, g if up else 0), (0, g if up else 0))])
        else: m.poly(c, *top)
        m.w = 1.5; m.lod < 2 and m.poly([e + d for e in c[::-1]], 'SIDING', CEDAR, 2)
        for a, b in ((1, 2), (3, 0)) + (((0, 1),) if i == 0 else ()) + (((2, 3),) if i == len(q) - 2 else ()): m.poly([c[a] + d, c[b] + d, c[b], c[a]], *edge)
        m.w = 1
    if skin:
        e = [T_(s1, t1, y), T_(s1, t0, y)] + [T_(s1, t, h) for t, h in p[::-1]]; f = [T_(s0, t1, y), T_(s0, t0, y)] + [T_(s0, t, h) for t, h in p[::-1]]; m.w = 2; m.poly(e, *skin); m.poly(f[::-1], *skin); m.w = 1
        if p[0][1] > y + .02: m.poly([T_(s0, t1, y), T_(s1, t1, y), T_(s1, t1, p[0][1]), T_(s0, t1, p[0][1])], *skin)
        if p[-1][1] > y + .02: m.poly([T_(s1, t0, y), T_(s0, t0, y), T_(s0, t0, p[-1][1]), T_(s1, t0, p[-1][1])], *skin)
def flatroof(m, x0, x1, z0, z1, y, o, ov=.45, th=.24, og=None): croof(m, x0, x1, z0, z1, y, [(0, 0), (1, 0)], None, o, 'x', ov, ov if og is None else og, th, ('CONCRETE', (.36, .34, .30)), ('METAL', FRAME))
def terrace(m, x0, x1, z0, z1, y, side='s'): # paved platform with rubble or board sides
    if side == 'd': m.bx(x0, x1, y - .16, y, z0, z1, 'WOOD', (.34, .22, .14)); m.lod == 0 and [m.bx(q - .006, q + .006, y, y + .002, z0, z1, 'WOOD', (.06, .04, .03), 0, 'dlrfb') for q in ()]; m.lod < 2 and m.bx(x0 + .08, x1 - .08, -2.5, y - .16, z0, z1 - .10, 'WOOD', (.05, .04, .035), 0, 'ud'); return
    m.bx(x0, x1, -2.5, y - .07, z0, z1, 'STONE', SSTONE, 3, 'ud'); m.bx(x0 - .03, x1 + .03, y - .07, y, z0, z1 + .03, 'STONE', PAVE, 2, 'd')
def balus(f, a0, a1, y, d=0, h=1.0, side=''): # thin dark balustrade with cables; side: l r returns of that wall
    m = f.m
    if m.lod == 2: return
    n = max(1, round((a1 - a0) / 1.5)); f.box(a0, a1, y + h - .04, y + h, d - .05, d, 'METAL', FRAME, 0, '')
    for q in lin(a0 + .02, a1 - .02, n): f.box(q - .02, q + .02, y, y + h - .04, d - .045, d - .005, 'METAL', FRAME, 0, 'ud')
    if m.lod == 0: [f.box(a0, a1, y + q, y + q + .012, d - .031, d - .019, 'METAL', (.30, .30, .30), 0, 'lr') for q in (.16, .30, .44, .58, .72, .85)]
def pergola(m, x0, x1, z0, z1, y, vine, seed, y0=0): # charcoal frame with cedar slats, vine over it
    if m.lod < 2: [m.bx(x - .06, x + .06, y0 - .5, y, z1 - .14, z1 - .02, 'METAL', FRAME, 0, 'ud') for x in lin(x0 + .08, x1 - .08, max(1, round((x1 - x0) / 3.2)))]
    m.bx(x0, x1, y, y + .18, z1 - .14, z1 - .02, 'METAL', FRAME); m.lod < 2 and [m.bx(x - .05, x + .05, y, y + .18, z0, z1 - .14, 'METAL', FRAME, 0, 'fb') for x in (x0 + .05, x1 - .05)]
    if m.lod == 0: [m.bx(x - .03, x + .03, y + .18, y + .28, z0, z1 + .25, 'WOOD', CEDAR, 0, 'b') for x in lin(x0 + .1, x1 - .1, round((x1 - x0) / .42))]
    elif m.lod == 1: m.bx(x0, x1, y + .19, y + .27, z0, z1 + .2, 'WOOD', tuple(c * .6 for c in CEDAR))
    if vine and m.lod < 2:
        r = random.Random(seed); g = 1 if m.lod == 0 else 2
        for k in range(150 if m.lod == 0 else 34): x, z = r.uniform(x0, x1), z1 + .12 - (z1 - z0) * r.random() ** 2; h = y + .30 - (.55 * r.random() ** 2 if z > z1 - .1 else -.06 * r.random()); s = r.uniform(.14, .24) * g; a = r.uniform(0, 6.28); u, v = V(cos(a), r.uniform(-.5, .3), sin(a)) * s, V(-sin(a), r.uniform(.1, .6), cos(a)) * s; c = r.uniform(.7, 1.15); q = V(x, h, z); m.poly([q - u - v * .5, q + u * .8 - v * .7, q + u * .6 + v, q - u * .7 + v * .8], 'LEAF', (.23 * c, .30 * c, .13 * c))
def stack(m, x, z, y0, y1, o, w=.75, d=.65): # white slab chimney
    m.w = 2; m.bx(x - w / 2, x + w / 2, y0, y1, z - d / 2, z + d / 2, 'SIDING', o.re, 6, 'd'); m.w = 1
    if m.lod < 2: m.bx(x - w / 2 + .06, x + w / 2 - .06, y1, y1 + .16, z - d / 2 + .06, z + d / 2 - .06, 'METAL', (.02, .02, .02), 0, 'd'); m.bx(x - w / 2 - .03, x + w / 2 + .03, y1 + .16, y1 + .24, z - d / 2 - .03, z + d / 2 + .03, 'SIDING', o.re, 6)
def spot(m, x, y, z): # wall lamp beside a door
    if m.lod < 2: m.bx(x - .05, x + .05, y - .15, y + .15, z, z + .10, 'METAL', FRAME); m.bx(x - .035, x + .035, y - .17, y - .15, z + .015, z + .085, 'EMISSIVE', (1, .72, .42), 30)
    m.lights.append((x, y - .25, z + .35, 9, 5.8, 3.0, 8, .15))
def olive(m, x, y, z, s=1.0, seed=1): # clay pot with a small olive tree or a round shrub
    if m.lod == 2: return
    n = 9 if m.lod == 0 else 6; [m.cyl((x, y + a * s, z), (x, y + b * s, z), p * s, q * s, n, 'SIDING', (.42, .34, .25), 6, False) for a, b, p, q in ((0, .30, .17, .27), (.30, .52, .27, .20))]; m.cyl((x, y + .44 * s, z), (x, y + .46 * s, z), .21 * s, .21 * s, n, 'WOOD', (.05, .04, .03))
    if seed & 1: m.cyl((x, y + .4 * s, z), (x + .05, y + 1.05 * s, z), .03, .02, 5, 'WOOD', (.25, .21, .17), 0, False); S.leaves(m, (x + .05, y + 1.35 * s, z), (.42 * s, .38 * s, .40 * s), 40, .15, (.27, .31, .20), seed)
    else: S.leaves(m, (x, y + .70 * s, z), (.36 * s, .30 * s, .36 * s), 34, .13, (.30, .32, .22), seed)
def vstep(m, x0, x1, y, z, run=.34): n = max(1, round(y / .17)); [m.bx(x0, x1, -.6 if k == 0 else y * k / n - .02, y * (k + 1) / n, z, z + run * (n - k), 'STONE', PAVE, 2, 'db') for k in range(n)] if m.lod < 2 else None
def carport(m, x0, x1, z0, z1, h, back=True, sides='l'): # timber roof on dark posts, boarded back
    m.w = 3; m.bx(x0, x1, h, h + .10, z0, z1, 'SIDING', CEDAR, 2, 'u'); m.poly([(x0, h + .22, z1), (x1, h + .22, z1), (x1, h + .22, z0), (x0, h + .22, z0)], 'ROOF'); m.w = 1; m.bx(x0 - .02, x1 + .02, h + .06, h + .24, z0 - .02, z1 + .02, 'METAL', FRAME, 0, 'ud')
    if m.lod < 2: [m.bx(x - .06, x + .06, -.6, h, z - .06, z + .06, 'METAL', FRAME, 0, 'ud') for x in (x0 + .12, x1 - .12) for z in (z1 - .12, z0 + .12)]
    if back: m.bx(x0 + .10, x1 - .10, .05, h, z0 + .08, z0 + .14, 'SIDING', CEDAR, 2)
    for s in sides: x = x0 + .10 if s == 'l' else x1 - .16; m.bx(x, x + .06, .05, h, z0 + .14, z0 + (z1 - z0) * .62, 'SIDING', CEDAR, 2)
PRO = dict(gable=lambda h: [(0, 0), (.5, h), (1, 0)], back=lambda h: [(0, h), (1, 0)], front=lambda h: [(0, 0), (1, h)], skew=lambda h: [(0, h * .35), (.36, h), (1, 0)])
def foot(m, x0, x1, z0, z1, y): m.lod < 2 and m.bx(x0 - .02, x1 + .02, -2.5, y, z0 - .02, z1 + .02, 'CONCRETE', (.40, .385, .36), 0, 'd')
VI = dict(re=REN, ce=(.40, .255, .150), sh=SHG, ed=('SIDING', (.36, .25, .165), 2), vine=1, gar=0)

def vi1(m, o): # single storey: broad gable or mono-pitch living room with a glass front, low wing behind a pergola
    m.door = CEDAR; m.seed = o.seed; L = m.lod; x0 = -o.W / 2; x1 = -x0; a = x0 + o.a; D = o.D; b = o.base; h = b + 2.75; zA, zB = -1.2, -3.2; A_, B_ = SK[o.sa](o), SK[o.sb](o); y0 = b if L < 2 else -2.5; c = (x0 + a) / 2; gw = o.a - 1.7
    walls(m, x0, a, -D, zA, y0, h, A_, 'fblr', f=[(c, b + .04, gw, 2.35, 'C4')], b=[(c - 1.6, b + .9, 1.6, 1.3, 'C2'), (c + 1.8, b + .9, 1.0, 1.3, 'C')], l=[(2.4, b + .04, 1.8, 2.3, 'C2'), (5.8, b + 1.0, 1.4, 1.1, 'C2')])
    croof(m, x0, a, -D, zA, h, PRO[o.ro](o.rise), A_, o, 'z', .55, 1.0 if o.ro != 'gable' else .7)
    if o.ro == 'gable': walls(m, c - 1.1, c + 1.1, zA - .3, zA + .06, h + .18, h + .98, ('METAL', FRAME), 'f', rec=.02, f=[(c, h + .24, 2.06, .68, 'C3')])
    walls(m, a, x1, -D + 1, zB, y0, h - .1, B_, 'fbr', f=[(a + 1.0, b + .02, 1.05, 2.2, 'D')] + ([(x1 - 1.75, .1, 2.8, 2.25, 'Gc'), (a + 3.0, b + .5, 1.6, 1.7, 'C2')] if o.gar else [((a + 2.1 + x1) / 2, b + .04, x1 - a - 3.0, 2.2, 'C3')]), b=[(a + 2, b + 1, 1.6, 1.2, 'C2'), (x1 - 2, b + 1, 1.6, 1.2, 'C2')], r=[(1.8, b + .9, 1.4, 1.3, 'C2')]); flatroof(m, a + .02, x1, -D + 1, zB, h - .1, o, .55, og=(0, .5))
    foot(m, x0, a, -D, zA, b); foot(m, a, x1, -D + 1, zB, b); terrace(m, x0 - .2, a, zA, .9, b - .02, o.te); terrace(m, a, x1 if not o.gar else x1 - 3.5, zB, -.3, b - .02, o.te); L < 2 and vstep(m, a + .3, a + 1.9, b - .02, -.3) or None; L < 2 and vstep(m, c - 1.2, c + 1.2, b - .02, .9, .20)
    if o.pe: pergola(m, a + .05, x1 if not o.gar else x1 - 3.5, zB, -.45, b + 2.3, o.vine, o.seed, b)
    olive(m, x0 + .5, b, .3, 1.15, o.seed); olive(m, a - .5, b, .35, .9, o.seed + 1); stack(m, a - .6 if o.ro != 'skew' else x0 + .9, -D * .55, h, h + max(1.3, o.rise + .55), o); spot(m, a + 1.8, b + 2.0, zB); m.lights.append((c, b + 2.2, zA + .6, 7, 4.6, 2.6, 9, .3)); centred(m, x0, x1, D); m.boxes = [(c, (zA - D) / 2, o.a / 2, (D + zA) / 2, -2.5, h + 1), ((a + x1) / 2, (zB - D + 1) / 2, (x1 - a) / 2, (D - 1 + zB) / 2, -2.5, h), (c, zA / 2 + .4, o.a / 2, .95, -2.5, b)]
family('hovi1', vi1, 'coast', 'vi,large,single', dict(VI, W=16, D=9.6, a=7.8, base=.36, sa='r', sb='c', ro='gable', rise=1.75, te='s', pe=1),
    dict(), dict(mir=1, ro='back', rise=1.5, sa='c', sb='r', re=REN3, vine=0), dict(a=7.2, gar=1, sb='s', re=REN2, sh=SHG2, rise=1.5), dict(mir=1, ro='skew', rise=1.4, sa='r', sb='s', te='d', base=.50), dict(ro='gable', a=8.4, W=15.4, sa='s', sb='r', gar=1, pe=0, rise=1.9, sh=SHG2, re=REN3))

def vi2(m, o): # two storeys: rendered ground floor, sandstone room pushed forward that carries the terrace, cedar upper storey
    m.door = CEDAR; m.seed = o.seed; L = m.lod; x0 = -o.W / 2; x1 = -x0; D = o.D; b = o.base; zM = -o.zm; h1 = b + 2.8; hu = h1 + .28 + 2.55; s0, s1 = x1 - o.sw, x1; u0, u1 = o.u0 + x0, o.u1 + x0; M_, S_, U_ = SK[o.sm](o), SK[o.ss](o), SK[o.su](o); y0 = b if L < 2 else -2.5; c = (s0 + s1) / 2; f1 = h1 + .28
    walls(m, x0, x1, -D, zM, y0, h1, M_, 'fblr', f=[((x0 + s0) / 2 + .5, b + .04, s0 - x0 - 2.7, 2.35, 'C3'), (x0 + .95, b + .02, 1.05, 2.2, 'D')], b=[(x0 + 2, b + .9, 1.6, 1.3, 'C2'), (x1 - 2.4, b + .04, 2.4, 2.2, 'C2')], l=[(2, b + .9, 1.4, 1.3, 'C2')], r=[(D - o.zm - 2, b + .9, 1.4, 1.3, 'C2')])
    walls(m, s0, s1, zM, 0, y0, h1, S_, 'flr', f=[(c, b + .4, o.sw - 1.9, 1.95, 'C3')], l=[(1.7, b + .04, 1.6, 2.2, 'C2')]); flatroof(m, x0, x1, -D, zM, h1, o, .12, .28); m.bx(s0 - .08, s1 + .08, h1, f1 + .02, zM, .10, 'STONE' if o.ss == 's' else 'SIDING', PAVE if o.ss == 's' else o.re, 2 if o.ss == 's' else 6)
    uw = u1 - u0; e0, e1 = max(u0, s0), min(u1, s1); zb = -D + .6; walls(m, u0, u1, zb, zM - .25, f1, hu, U_, 'fblr', f=[((u0 + u1) / 2, f1 + .04, uw - 1.3, 2.3, 'C4')], b=[(u0 + 1.6, f1 + .9, 1.4, 1.2, 'C2'), (u1 - 1.6, f1 + .9, 1.4, 1.2, 'C2')], l=[(1.8, f1 + .3, 1.3, 1.9, 'C2')], r=[(1.8, f1 + .3, 1.3, 1.9, 'C2')])
    if o.ro == 'flat': flatroof(m, u0, u1, zb, zM - .25, hu, o, .8)
    else: croof(m, u0, u1, zb, zM - .25, hu, PRO[o.ro](o.rise), U_, o, 'z', .55, 1.0); walls(m, u0 + 1.0, u1 - 1.0, zM - .5, zM - .19, hu - .05, hu + .40, ('METAL', FRAME), 'f', rec=.02, f=[((u0 + u1) / 2, hu, uw - 2.1, .36, 'C4')]) if o.ro in ('skew', 'gable') and o.rise > 1.2 else None
    f = W(m, 'f', .06); balus(f, s0, s1, f1 + .02); balus(W(m, 'r', s1 + .04), 0, -zM - .3, f1 + .02); balus(W(m, 'l', s0 - .04), zM, -.0, f1 + .02); u0 < s0 - .3 and balus(W(m, 'f', zM + .08), x0 + .05, s0 - .05, f1)
    foot(m, x0, x1, -D, zM, b); foot(m, s0, s1, zM, 0, b); terrace(m, x0, s0, zM, zM + 3.0, b - .02, 's'); vstep(m, x0 + .3, x0 + 2.0, b - .02, zM + 3.0); o.pe and pergola(m, x0 + 1.9, s0 - .05, zM, zM + 2.9, b + 2.35, o.vine, o.seed, b)
    olive(m, s0 + .7, f1 + .02, -.7, 1.0, o.seed); olive(m, s0 - .5, b, zM + 2.5, 1.1, o.seed + 1); stack(m, (u0 - .45 if u0 - x0 > 1.2 else u1 + .45), -D * .62, h1, hu + max(.7, o.rise + .5 if o.ro != 'flat' else .9), o, .8, .9); spot(m, x0 + 1.72, b + 2.0, zM); m.lights.append(((u0 + u1) / 2, f1 + 2.1, zM + .5, 7, 4.6, 2.6, 9, .3)); centred(m, x0, x1, D)
    m.boxes = [(0, (zM - D) / 2, o.W / 2, (D + zM) / 2, -2.5, h1), (c, zM / 2, o.sw / 2, -zM / 2, -2.5, h1 + .3), ((u0 + u1) / 2, (zM - D) / 2, uw / 2, (D + zM) / 2 - .4, h1, hu + 1)]
family('hovi2', vi2, 'coast', 'vi,large,twostorey', dict(VI, W=14, D=11, zm=4.2, base=.32, sw=6.4, u0=5.2, u1=13.4, sm='r', ss='s', su='c', ro='skew', rise=1.7, pe=1),
    dict(), dict(mir=1, ro='flat', u0=1.0, u1=9.6, su='r', sm='c', re=REN3, vine=0), dict(ro='gable', rise=1.35, su='r', sm='s', ss='r', re=REN2, u0=6.0, u1=14, sh=SHG2), dict(mir=1, ro='back', rise=1.2, u0=4.2, u1=12.2, pe=0, sw=7.0), dict(ro='gable', rise=1.5, su='c', u0=7.0, u1=13.6, W=14.6, sw=7.2, sh=SHG2, re=REN3, base=.5))

def vi3(m, o): # L-plan around a courtyard terrace: gabled wing towards the street, long low wing behind
    m.door = CEDAR; m.seed = o.seed; L = m.lod; x0 = -o.W / 2; x1 = -x0; D = o.D; b = o.base; a = x0 + o.a; zB = -o.zb; hA = b + (2.75 if not o.two else 5.45); hB = b + 2.7; A_, B_, S_ = SK[o.sa](o), SK[o.sb](o), SK['s'](o); y0 = b if L < 2 else -2.5; c = (x0 + a) / 2; yf = b + 2.75
    lw = [(c, b + (.04 if not o.gar else 0), o.a - 1.8, 2.35, 'Gc' if o.gar else 'C3')]; walls(m, x0, a, -D, 0, y0, hA if not o.two else yf, S_ if o.two and o.st else A_, 'fblr', f=lw, b=[(c, b + .9, 1.8, 1.3, 'C2')], l=[(2.5, b + .9, 1.6, 1.3, 'C2'), (7, b + .9, 1.6, 1.3, 'C2')], r=[(o.zb / 2, b + .04, o.zb - 2.6, 2.3, 'C3')])
    if o.two: walls(m, x0, a, -D, 0, yf, hA, A_, 'fblr', f=[(c, yf + .25, o.a - 2.2, 2.1, 'C3')], b=[(c, yf + .9, 1.8, 1.3, 'C2')], l=[(3, yf + .9, 1.4, 1.3, 'C2'), (8, yf + .9, 1.4, 1.3, 'C2')], r=[(2.2, yf + .9, 1.4, 1.3, 'C2')]); W(m, 'f', 0).box(x0 - .02, a + .02, yf - .1, yf + .1, 0, 1.0, 'SIDING', o.re, 6, 'b'); balus(W(m, 'f', 1.0), x0, a, yf + .1); [balus(W(m, s_, p_), *q_, yf + .1) for s_, p_, q_ in (('l', x0, (.02, .95)), ('r', a, (-.95, -.02)))]
    croof(m, x0, a, -D, 0, hA, PRO['gable'](o.rise), A_, o, 'z', .5, .55); walls(m, a, x1, -D, zB, y0, hB, B_, 'fbr', f=[(a + 1.0, b + .02, 1.05, 2.2, 'D'), ((a + 1.9 + x1) / 2, b + .04, x1 - a - 2.9, 2.3, 'C4')], b=[(a + 2, b + .9, 1.6, 1.3, 'C2'), (x1 - 2, b + .9, 1.6, 1.3, 'C2')], r=[(2.4, b + .9, 1.6, 1.3, 'C2')])
    if o.rb == 'flat': flatroof(m, a + .02, x1, -D, zB, hB, o, .5, og=(0, .45))
    else: croof(m, a + .02, x1, -D, zB, hB, PRO[o.rb](o.rise * .85), B_, o, 'x', .55, (0, .4))
    foot(m, x0, a, -D, 0, b); foot(m, a, x1, -D, zB, b); terrace(m, a, x1, zB, -1.4, b - .02, o.te); vstep(m, a + .4, a + 2.4, b - .02, -1.4)
    if o.wa and L < 2: m.bx(a + 3.0, x1, b, b + .55, -1.75, -1.42, 'STONE', SSTONE, 3, 'du'); m.bx(a + 2.97, x1 + .03, b + .55, b + .62, -1.78, -1.39, 'STONE', PAVE, 2)
    if o.pe: pergola(m, a + .05, x1, zB, zB + 2.8, b + 2.32, o.vine, o.seed, b)
    olive(m, x1 - .7, b, -2.2, 1.2, o.seed); olive(m, a + .7, b, zB + 1.6, .9, o.seed + 1); stack(m, a - .1, -D + 2.0, hB - .3, hA + o.rise + .5, o, .8, 1.0); spot(m, a + 1.8, b + 2.0, zB); m.lights.append((c, b + 2.2, .5, 7, 4.6, 2.6, 9, .3)); centred(m, x0, x1, D); m.boxes = [(c, -D / 2, o.a / 2, D / 2, -2.5, hA + 1), ((a + x1) / 2, (zB - D) / 2, (x1 - a) / 2, (D + zB) / 2, -2.5, hB + .6)]
family('hovi3', vi3, 'coast', 'vi,large,lplan', dict(VI, W=15, D=12.6, a=6.0, zb=6.4, base=.32, two=0, st=0, sa='r', sb='c', rb='flat', rise=1.6, te='s', wa=1, pe=1),
    dict(), dict(mir=1, two=1, st=1, rise=1.4, sb='r', re=REN3, a=6.4), dict(sa='c', sb='r', gar=1, rb='gable', sh=SHG2, vine=0, wa=0, rise=1.5), dict(mir=1, two=1, st=0, sa='r', sb='s', gar=1, re=REN2, rise=1.5, pe=0), dict(rb='gable', sa='s', sb='c', te='d', wa=0, W=14.2, rise=1.7, base=.5, sh=SHG2))

def vi4(m, o): # beach cabin of cedar boards with a sun deck under the roof
    m.door = CEDAR; m.seed = o.seed; L = m.lod; an = o.ann; x0 = -(o.W + an) / 2; x1 = x0 + o.W; D = o.D; b = o.base; z = -o.dk; h = b + 2.45; A_ = SK[o.sa](o); y0 = b if L < 2 else -2.5; c = (x0 + x1) / 2
    walls(m, x0, x1, -D, z, y0, h, A_, 'fblr', f=[(c + .35, b + .04, o.W - 2.6, 2.2, 'C3'), (x0 + .85, b + .02, .95, 2.15, 'D')], b=[(c, b + 1.0, 1.4, 1.1, 'C2')], l=[(1.6, b + .9, 1.2, 1.2, 'C2')], r=[] if an else [(1.6, b + .9, 1.2, 1.2, 'C2')]); ax = 'z' if o.gf else 'x'
    croof(m, x0, x1, -D, z, h, PRO[o.ro](o.rise), A_, o, ax, .45, .45) if ax == 'x' else croof(m, x0, x1, -D, z, h, PRO[o.ro](o.rise), A_, o, 'z', .45, 1.1)
    if o.gf and o.rise > 1.2: walls(m, c - .9, c + .9, z - .3, z + .06, h + .16, h + .80, ('METAL', FRAME), 'f', rec=.02, f=[(c, h + .20, 1.72, .56, 'C2')])
    foot(m, x0, x1, -D, z, b); terrace(m, x0 - .1, x1 + (an if an else .1), z, 0, b - .02, 'd'); vstep(m, x0 + .4, x0 + 1.9, b - .02, 0, .30)
    if L < 2 and o.pt: [m.bx(q - .05, q + .05, b, h + (.0 if o.gf else -.1), -.95, -.85, 'METAL', FRAME, 0, 'ud') for q in ((x0 + .05, x1 - .05) if o.gf else ())]
    if b > .4: balus(W(m, 'f', -.04), x0 + 2.1, x1 + an, b - .02, 0, .95)
    if an: walls(m, x1, x1 + an, -D + 1.4, z - .8, y0, h - .3, SK[o.sn](o), 'fbr', f=[(x1 + an / 2, b + .02, .9, 2.0, 'D')], r=[(1.4, b + 1.1, 1.0, .8, 'C')]); croof(m, x1 + .02, x1 + an, -D + 1.4, z - .8, h - .3, PRO['back' if o.gf else 'front'](.3), SK[o.sn](o), o, 'x', .3, .0, .16); foot(m, x1, x1 + an, -D + 1.4, z - .8, b)
    if o.ch: stack(m, x1 - .75, -D + 1.2, h, h + o.rise + .75, o, .6, .6)
    else: m.cyl((x1 - 1.2, h, -D + 1.6), (x1 - 1.2, h + o.rise + .8, -D + 1.6), .09, .09, 8 if L == 0 else 5, 'METAL', FRAME); L == 0 and m.cyl((x1 - 1.2, h + o.rise + .85, -D + 1.6), (x1 - 1.2, h + o.rise + .97, -D + 1.6), .16, .03, 8, 'METAL', FRAME)
    olive(m, x1 - .35, b, -.55, .9, o.seed); spot(m, x0 + 1.55, b + 2.0, z); centred(m, x0, x1 + an, D); m.boxes = [((x0 + x1 + an) / 2, (z - D) / 2, (o.W + an) / 2, (D + z) / 2, -2.5, h + .8), ((x0 + x1 + an) / 2, z / 2, (o.W + an) / 2, -z / 2, -2.5, b)]
family('hovi4', vi4, 'coast', 'vi,small,cabin', dict(VI, W=6.6, D=7.4, dk=2.1, base=.36, sa='c', sn='r', ro='gable', gf=1, rise=1.5, ann=0, ch=0, pt=1),
    dict(), dict(mir=1, gf=0, ro='back', rise=1.0, ch=1, W=7.0, sh=SHG2), dict(ann=2.4, sa='r', sn='c', rise=1.7, ch=1), dict(mir=1, base=.72, W=6.2, rise=1.35, ce=(.34, .225, .14)), dict(gf=0, ro='gable', rise=1.3, ann=2.2, W=6.4, sn='c', sa='r', re=REN3, sh=SHG2))

# ============================================================ 4) farms: weathered timber and cream plaster, big tiled or thatched roofs, verandas, log piles
FPL, FPL2, FPL3, FT, FT2, FT3, THA, THA2 = (.62, .535, .40), (.66, .59, .47), (.56, .475, .345), (.150, .104, .072), (.185, .145, .110), (.205, .175, .145), (.60, .54, .44), (.50, .47, .40)
FA = dict(pl=FPL, tb=FT, tile=T1, base=.45, low=1.35, pitch=.50, th=.5, ann=0, up=2.35, th_=THA)
def fbays(m, o, P, x0, L, y1, dk=1): # front: bays between posts, a veranda along every run of sliding doors
    lod = m.lod; a = x0; run = None; m.w = 3; bays(m, lod, P, x0, o.base + .03, y1, L, o.tb, .15, o.seed); m.w = 1; beam(m, lod, P, x0, x0 + sum(q[0] for q in L), y1 + .06, .2, .1, o.tb)
    for w, k, *v in L + [(0, '')]:
        if k == 'pw': boards(m, P, a, a + w, o.base, o.low, .02 if lod < 2 else .05, o.tb); beam(m, lod, P, a, a + w, o.low, .1, .05, o.tb)
        if k == 'door': doorstep(m, o, a + w / 2, w * .55, P)
        slide = k in ('shoji', 'glass', 'amado', 'lat')
        if slide and run is None: run = a
        if not slide and run is not None: dk and deck(m, lod, P, run + .05, a - .05, o.base + .03, 1.05, (.21, .16, .12)); run = None
        a += w
def fa1(m, o): # two storeys under tiles: lower roof around the house on posts, rows of sliding windows above
    lod = m.lod; W, D, a = o.W, o.D, o.ann; x0 = -(W + a) / 2; x1 = x0 + W; h1 = o.base + 2.5; h2 = h1 + o.up; P = fr('f', 0); i0, i1 = x0 + o.inl, x1 - o.inr
    jwalls(m, o, x0, x1, -D, 0, h1 + .1, win=[('r', 2.4, 1.45, 1.6, .95, 'g'), ('l', 2.4, 1.45, 1.6, .95, 'g'), ('l', 5.8, 1.45, 1.2, .95, 'l'), ('b', -3, 1.3, 2.0, 1.1, 'g'), ('b', 2.6, 1.3, 1.8, 1.1, 'g')][1 if a else 0:]); fbays(m, o, P, x0, o.front, h1 - .2)
    jwalls(m, SimpleNamespace(**{**vars(o), 'base': h1, 'low': h1 + .95}), i0, i1, -D + .3, -.3, h2, win=[('r', 2.2, h1 + 1.0, 1.3, .95, 'g'), ('l', 2.2, h1 + 1.0, 1.3, .95, 'g'), ('b', -1.8, h1 + 1.0, 1.7, .95, 'g'), ('b', 1.8, h1 + 1.0, 1.7, .95, 'g')])
    U = fr('f', -.3); bays(m, lod, U, i0, h1 + .95, h2 - .12, [(o.e, 'wall'), *[((i1 - i0 - 2 * o.e) / o.n, *o.uw)] * o.n, (o.e, 'wall')], o.tb, .13, o.seed + 9); boards(m, U, i0, i1, h1 + .3, h1 + .95, .02 if lod < 2 else .05, o.tb); beam(m, lod, U, i0, i1, h1 + .95, .12, .07, o.tb)
    s_ = 'lfr' if not a else 'lf'; skirt(m, lod, x0 + .001, x1 - .001, -D, 0, h1 + .62, 1.05, .46, s_, o.tile, wood=o.tb, raft=.55); lod < 2 and [m.poly([(x0, h1 + .1, 0), (x1, h1 + .1, 0), (x1, h1 + .62, 0), (x0, h1 + .62, 0)], 'WOOD', o.tb)]
    lod < 2 and m.poly([(x0, h1 + .61, 0), (x1, h1 + .61, 0), (x1, h1 + .66, -.31), (x0, h1 + .66, -.31)], 'KAWARA', o.tile); lod < 2 and [m.poly([(q0, h1 + .61, 0), (q1, h1 + .61, 0), (q1, h1 + .61, -D), (q0, h1 + .61, -D)], 'KAWARA', o.tile) for q0, q1 in ((x0, i0), (i1, x1)) if q1 - q0 > .05]
    T.roof(m, lod, i0, i1, -D + .3, -.3, h2, o.pitch, 1.05, .75, o.th, o.tile, o.ax, up=.14 if o.th else .05, wood=o.tb, raft=.55, caps='f', wall=('SIDING', o.pl, 6), rh=.42, rw=.18, lo=True)
    lod < 2 and [post(m, lod, fr('f', .84), q, .0, h1 + .0, .13, .10, o.tb) for q in (x0 - .1, x0 + W * .36, x1 - .25)]
    if a: jwalls(m, o, x1, x1 + a, -D + 1, -1.3, 2.6, 'rfb', win=[('r', 3, 1.45, 1.4, .8, 'g')], cut='l'); Q = fr('f', -1.3); firewood(m, lod, Q, x1 + .25, x1 + a - .25, .02, 1.45, .06, .42, o.seed, .15); troof(m, o, x1 + .02, x1 + a, -D + 1, -1.3, 2.6, .9, .5, th=0, pitch=.42, lo=True)
    else: firewood(m, lod, fr('r', x1), 3.6, 6.6, .02, 1.2, .08, .42, o.seed, .15)
    d = x0; e = 0
    for w, k, *v in o.front: e = d if k == 'door' else e; d += w
    lamps(m, (e + .05, h1 - .30, .6), r=.17, h=.44); centred(m, x0, x1 + a, D); m.boxes = [((x0 + x1) / 2, -D / 2, W / 2, D / 2, -2.5, h2 + 1.2)] + ([(x1 + a / 2, -D / 2 + .15, a / 2, D / 2 - 1.15, -2.5, 3)] if a else [])
gl = lambda w, s=1: (w, 'glass', s)
family('hofa1', fa1, 'trad', 'fa,large,house', dict(FA, W=12.4, D=8.8, inl=.0, inr=.0, e=1.2, n=4, uw=('shoji', 20), ax='x', front=[(2.4, 'pw'), sh(2.6), sh(2.6), (2.2, 'door', 18), (2.6, 'lat', 14)]),
    dict(), dict(mir=1, ann=3.6, th=0, pitch=.56, tb=FT2, pl=FPL2, uw=('lat', 15), n=3, front=[gl(3.0, 5), gl(3.0, 8), (2.3, 'door', 18), (4.1, 'pw')]), dict(inl=2.2, inr=.0, W=13, n=3, tile=(.185, .190, .200), tb=FT3, front=[(2.8, 'amado', FT), sh(3.0), sh(3.0), (2.2, 'door', 18), (2.0, 'pw')]),
    dict(mir=1, W=11.6, up=2.1, pl=FPL3, uw=('glass', 7), n=4, front=[(2.2, 'door', 18), sh(3.2), sh(3.2), (3.0, 'pw')]), dict(ann=3.2, inl=1.6, inr=1.6, W=12.8, th=.6, pitch=.54, tb=FT2, n=3, front=[(3.2, 'lat', 14), (2.4, 'door', 18), gl(3.6, 3), sh(3.6)]), lo=3800, hi=5400)

def fa2(m, o): # low house under thick thatch; annex: tiled kitchen wing
    lod = m.lod; W, D, a = o.W, o.D, o.ann; x0 = -(W + a) / 2; x1 = x0 + W; h = o.base + 2.7; P = fr('f', 0)
    jwalls(m, o, x0, x1, -D, 0, h, win=[('r', 2.2, 1.4, 1.6, 1.0, 'g'), ('r', 5.4, 1.4, 1.2, 1.0, 'l'), ('l', 2.2, 1.4, 1.6, 1.0, 'g'), ('l', 5.4, 1.4, 1.2, 1.0, 'l'), ('b', -3, 1.3, 2.2, 1.1, 'g'), ('b', 2.6, 1.3, 1.8, 1.1, 'g')][2 if a else 0:]); fbays(m, o, P, x0, o.front, h - .55)
    T.roof(m, lod, x0, x1, -D, 0, h, o.pitch, 1.1, .9 if not o.th else None, o.th, o.th_, 'x', c=-.10, up=0, mat='THATCH', par=0, thick=.50, wood=o.tb, raft=.55, wall=('SIDING', o.pl, 6) if not o.th else ('WOOD', SOOT, 0), go=.35)
    if o.pen: skirt(m, lod, x0 + o.pen, x1, -D, 0, h - .35, 1.25, .35, 'f', o.tile, wood=o.tb, raft=.55); lod < 2 and [post(m, lod, fr('f', 1.02), q, 0, h - .72, .12, .10, o.tb) for q in lin(x0 + o.pen + .1, x1 - .1, 3)]
    if a: jwalls(m, o, x1, x1 + a, -D + .8, -1.5, 2.7, 'rfb', win=[('f', 0, 1.4, a * .5, .9, 'g'), ('r', 2.6, 1.4, 1.4, .9, 'g')], cut='l'); troof(m, o, x1 + .02, x1 + a, -D + .8, -1.5, 2.7, .8, .6, 'x', th=0, pitch=.46, lo=True); lod < 2 and m.cyl((x1 + a - .8, 3, -D * .6), (x1 + a - .8, 5.2, -D * .6), .13, .13, 8 if lod == 0 else 5, 'METAL', IRON)
    else: firewood(m, lod, fr('l', x0), -6.4, -3.6, .02, 1.3, .06, .42, o.seed, .15)
    d = x0; e = 0
    for w, k, *v in o.front: e = d if k == 'door' else e; d += w
    lamps(m, (e + .05, h - .75, .45), r=.17, h=.44); centred(m, x0, x1 + a, D); m.boxes = [((x0 + x1) / 2, -D / 2, W / 2, D / 2, -2.5, h + 2)] + ([(x1 + a / 2, -D / 2 + .35, a / 2, D / 2 - 1.15, -2.5, 3)] if a else [])
family('hofa2', fa2, 'trad', 'fa,house', dict(FA, W=12.6, D=8.0, pitch=.98, th=.72, pen=0, front=[(2.4, 'pw'), (2.2, 'door', 20), sh(2.8), sh(2.8), (2.4, 'amado', FT)], tag=',large'),
    dict(), dict(mir=1, th=0, pitch=1.10, tb=FT2, pl=FPL2, W=11.6, front=[(2.0, 'amado', FT2), sh(2.8), sh(2.8), (2.2, 'door', 20), (1.8, 'pw')]), dict(ann=4.0, W=11.0, pl=FPL3, th_=THA2, front=[(3.0, 'lat', 15), (2.2, 'door', 20), gl(2.9, 4), sh(2.9)]),
    dict(mir=1, th=1, pitch=.90, W=10.0, tb=FT3, front=[(2.2, 'pw'), (2.0, 'door', 20), sh(2.9), sh(2.9)], tag=',small'), dict(ann=3.4, W=10.4, th=.6, pitch=1.04, th_=THA2, tb=FT2, front=[sh(2.7), sh(2.7), (2.2, 'door', 20), (2.8, 'pw')]), lo=3600)

def fa3(m, o): # one storey, L-shaped: boarded main house and a gabled wing standing forward, veranda in the corner
    lod = m.lod; W, D, w, e = o.W, o.D, o.wing, o.wd; x0 = -W / 2; x1 = -x0; z = -e; h = o.base + 2.6; P, Q = fr('f', z), fr('f', 0); a = x0 + w; c = x0 + w / 2
    jwalls(m, o, x0, x1, -D, z, h, win=[('r', 2.0, 1.55, 1.5, .9, 'g'), ('r', 4.4, 1.55, 1.1, .9, 'l'), ('l', 3.4, 1.55, 1.5, .9, 'g'), ('b', -2.2, 1.45, 1.8, 1.0, 'g'), ('b', 2.2, 1.45, 1.5, 1.0, 'g')]); fbays(m, o, P, a, o.front, h - .35)
    jwalls(m, o, x0, a, z - .3, 0, h, 'rfl', mid=2.55, cut='b', win=[('f', 0, 1.45, w * .52, 1.05, o.ww), ('l', 1.6, 1.55, 1.0, .9, 'l')]); T.roof(m, lod, x0, x1, -D, z, h, o.pitch, 1.0, .7, o.th, o.tile, 'x', up=.12 if o.th else 0, wood=o.tb, raft=.55, wall=('SIDING', o.pl, 6), rh=.40, rw=.17, lo=True)
    top, _, _ = T.roof(m, lod, x0, a, z - 3.2, 0, h, o.pitch * 1.02, .75, .8, 0, o.tile, 'z', up=0, wood=o.tb, raft=.55, wall=('SIDING', o.pl, 6), rh=.38, rw=.16, lo=True); beam(m, lod, Q, x0, a, h - .05, .2, .09, o.tb); g = w / 2 * o.pitch; lod < 2 and [post(m, lod, Q, c + k * w / 4, h, h + g * (1 - abs(k) / 2) - .1, .13, .05, o.tb) for k in (-1, 0, 1)]; beam(m, lod, Q, c - w / 4 - .1, c + w / 4 + .1, h + g * .45, .11, .07, o.tb)
    if o.log: firewood(m, lod, Q, x0 + .2, a - .2, .02, 1.05, .06, .40, o.seed, .15)
    d = a; k0 = 0
    for b in o.front: k0 = d if b[1] == 'door' else k0; d += b[0]
    lamps(m, (k0 + .05, h - .45, z + .45), r=.17, h=.44); centred(m, x0, x1, D); m.boxes = [(0, (z - D) / 2, W / 2, (D + z) / 2, -2.5, h + 1), (c, z / 2, w / 2, e / 2, -2.5, h + 1)]
family('hofa3', fa3, 'trad', 'fa,small,house', dict(FA, W=10.6, D=8.8, wing=4.2, wd=2.2, th=0, pitch=.50, low=1.45, ww='g', log=0, front=[(2.0, 'door', 18), sh(2.2), sh(2.2)]),
    dict(), dict(mir=1, th=.5, W=11.4, tb=FT2, pl=FPL2, log=1, wing=4.6, front=[gl(2.4, 6), gl(2.4, 3), (2.0, 'door', 18)]), dict(wd=2.8, W=9.8, pitch=.58, tb=FT3, pl=FPL3, tile=(.185, .190, .200), ww='l', front=[(2.0, 'door', 18), (3.6, 'lat', 14)]), dict(mir=1, wing=3.8, th=.45, base=.6, front=[(2.2, 'pw'), (2.0, 'door', 18), sh(2.6)]), dict(W=11.0, wing=4.4, log=1, pl=FPL2, tb=FT2, pitch=.46, front=[(2.0, 'door', 18), gl(4.6, 9)]), lo=3800, hi=5400)

def barn(m, o): # boarded barn, gable with the big doors to the yard; side: open lean-to with hay and logs
    lod = m.lod; W, D, a = o.W, o.D, o.ann; x0 = -(W + a) / 2; x1 = x0 + W; h = o.h; P = fr('f', 0); c = (x0 + x1) / 2; col = o.tb; th = o.mat == 'THATCH'; body(m, lod, x0, x1, -D, 0, h, 'SIDING', col, 2, .5, 3, (.62, .60, .56))
    for s, p, a0, a1 in (('f', 0, x0, x1), ('b', -D, -x1, -x0), ('l', x0, -D, 0), ('r', x1, 0, D)): lod < 2 and timber(m, lod, fr(s, p), a0, a1, .5, h, max(2, round((a1 - a0) / 3.0) + 1), (h - .08, 2.75 if h > 3 else 1.6), DK, .15, .06)
    ry, *_ = T.roof(m, lod, x0, x1, -D, 0, h, o.pitch, .85, .8, 0, o.th_ if th else o.tile, 'z', up=0, mat=o.mat, par=0 if th else 1, thick=.42 if th else .15, wood=DK, raft=.6, wall=('SIDING', col, 2), rh=.38, rw=.17, **({} if not th else dict(c=-.06, go=.3)), lo=True)
    dw = o.dw; qd(m, P, c - dw, c + dw, .06, 2.6, .05, 'SIDING', tuple(k * .72 for k in col), 2)
    if lod < 2: bx(m, P, c - dw - .3, c + dw + .3, 2.62, 2.80, 0, .16, 'WOOD', DK); [bx(m, P, q - .06, q + .06, .06, 2.6, .05, .10, 'WOOD', DK) for q in (c - dw + .06, c - .07, c + .07, c + dw - .06)]; [bx(m, P, c + s * dw / 2 - dw / 2 + .1, c + s * dw / 2 + dw / 2 - .1, y - .06, y + .06, .05, .09, 'WOOD', DK) for s in (-1, 1) for y in (.35, 1.35, 2.35)]; bx(m, P, c - 1.2, c + 1.2, -.5, .07, 0, .7, 'STONE', (.75, .73, .68), 2, 'bd')
    y = h + (.45 if h < 3.6 else .2); qd(m, P, c - .75, c + .75, y, y + 1.15, .03, 'WOOD', (.035, .026, .02)); lod < 2 and [bx(m, P, *q, 0, .09, 'WOOD', DK) for q in ((c - .85, c + .85, y - .12, y), (c - .85, c + .85, y + 1.15, y + 1.25), (c - .85, c - .75, y, y + 1.15), (c + .75, c + .85, y, y + 1.15))]; lod == 0 and [m.box((c - .45 + k * .45, y + .18, -.05), (.21, .17, .10), 'THATCH', (.95, .80, .52)) for k in range(3)]
    m.lights = [(c, 3.05, .55, 8, 5.2, 2.4, 9, .15)]; lod < 2 and (m.cyl((c, 3.05, .1), (c, 3.18, .5), .02, .02, 5, 'METAL', IRON), m.cyl((c, 3.02, .5), (c, 3.18, .5), .17, .04, 8, 'METAL', IRON), m.box((c, 3.0, .5), (.05, .04, .05), 'EMISSIVE', (1, .72, .42), 30))
    if a:
        yh = 2.55; Q = T.Slope(fr('r', x1 + a + .4), a + .4, yh - .15, .75, lambda t: .6, lambda t: D - .6, 0); Q.sheet(m, [0, 1], [0, 1], 'KAWARA', o.tile, 1); lod < 2 and Q.eave(m, lod, [0, 1], 'KAWARA', o.tile, .14, DK, 1, .7, False, under=.5)
        lod < 2 and [m.bx(x1 + a - .16, x1 + a, -.5, yh, q - .08, q + .08, 'WOOD', DK, 0, 'ud') for q in lin(-D + .9, -.9, 3)]; firewood(m, lod, fr('r', x1), 1.2, D * .55, .02, 1.6, .06, .5, o.seed, .16); r = random.Random(o.seed); [m.box((x1 + a * .55, .24 + (k // 3) * .44, -D * .62 - (k % 3) * 1.0 + r.uniform(-.05, .05)), (.36, .21, .46), 'THATCH', (.95, .80, .52), 0, r.uniform(-.08, .08)) for k in range(5 if lod == 0 else 0)]
    centred(m, x0, x1 + a, D); m.boxes = [(c, -D / 2, W / 2, D / 2, -2.5, h + 1.5)] + ([(x1 + .35, -D / 2, .35, D / 2 - 1, -.5, 1.8), (x1 + a - .08, -D / 2, .1, D / 2 - .8, -.5, 2.5)] if a else [])
BA = dict(FA, W=7.4, D=9.6, h=3.9, pitch=.62, mat='KAWARA', dw=1.5, tb=FT2)
for k, v in enumerate((dict(), dict(mir=1, ann=2.8, h=3.5, tb=FT3, W=6.8), dict(mat='THATCH', pitch=1.05, h=3.1, tb=FT, th_=THA2, W=7.8, D=8.8))): put('hofabarn' + 'abc'[k], barn, 'trad', 'fa,barn,large', SimpleNamespace(**{**dict(mir=0, seed=k * 9 + 5), **BA, **v}), (4600, 850, 60))
def shed(m, o): # tool shed: boards, sliding door, tiled single or double slope
    lod = m.lod; W, D, h = o.W, o.D, 2.25; P = fr('f', 0); x = W / 2; body(m, lod, -x, x, -D, 0, h, 'SIDING', o.tb, 2, .22, 3, (.62, .60, .56))
    lod < 2 and [timber(m, lod, fr(s, p), a0, a1, .22, h, 2, (h - .07,), DK, .11, .045) for s, p, a0, a1 in (('f', 0, -x, x), ('b', -D, -x, x), ('l', -x, -D, 0), ('r', x, 0, D))]
    if o.gab: T.roof(m, lod, -x, x, -D, 0, h, .52, .5, .4, 0, o.tile, 'x', up=0, wood=DK, raft=.5, wall=('SIDING', o.tb, 2), rh=.26, rw=.13, lo=True)
    else:
        Q = T.Slope(fr('f', .5), D + .9, h + .05, .95, lambda t: -x - .3, lambda t: x + .3, 0); Q.sheet(m, [0, 1], [0, 1], 'KAWARA', o.tile, 1); f = lambda z: h + .05 + (.5 - z) / (D + .9) * .95 - .12; lod < 2 and Q.eave(m, lod, [0, 1], 'KAWARA', o.tile, .12, DK, 1, .5, False, under=.5)
        for s in (-1, 1): m.poly([(s * x, h - .01, 0), (s * x, h - .01, -D), (s * x, f(-D), -D), (s * x, f(0), 0)][::s], 'SIDING', o.tb, 2)
        m.poly([(x, h - .01, -D), (-x, h - .01, -D), (-x, f(-D), -D), (x, f(-D), -D)], 'SIDING', o.tb, 2); m.poly([(-x, h - .01, 0), (x, h - .01, 0), (x, f(0), 0), (-x, f(0), 0)], 'SIDING', o.tb, 2)
    a = -x + .25 + .75; qd(m, P, a - .75, a + .75, .1, 1.98, .05, 'SIDING', tuple(k * .72 for k in o.tb), 2)
    if lod < 2: bx(m, P, a - .85, x - .2, 1.98, 2.10, 0, .12, 'WOOD', DK); [bx(m, P, a - .75, a + .75, y - .05, y + .05, .05, .085, 'WOOD', DK) for y in (.3, 1.75)]
    firewood(m, lod, P, a + .95, x - .1, .02, 1.15, .06, .36, o.seed, .15) if o.log else jwin(m, P, x - 1.0, x - .3, 1.05, 1.65, 'g', o); m.hx, m.hz = x, D / 2; m.boxes = None
for k, v in enumerate((dict(), dict(mir=1, gab=0, W=3.4, D=2.4, tb=FT3, log=0))): put('hofashed' + 'ab'[k], shed, 'trad', 'fa,shed,small', SimpleNamespace(**{**dict(mir=0, seed=k * 9 + 5, gab=1, log=1), **FA, **dict(W=4.0, D=2.8, tb=FT2), **v}), (2200, 500, 60))

# ============================================================ 2) Heisei suburb (1989-2019): ivory boards or render, brown tiles, dark slate or tiled roofs, bronze sashes with shutter boxes, balconies with closed fronts. 60 % ivory and beige, 30 % dark brown, 10 % warm wood
IVO, IVO2, IVO3, TILE, DBR, HWOOD, BRZ, HSL, HSL2, FLOOR = (.80, .745, .645), (.70, .635, .535), (.765, .735, .675), (.315, .225, .165), (.150, .112, .088), (.36, .215, .125), (.105, .080, .062), (.112, .104, .102), (.150, .125, .108), (.40, .335, .275)
HSK = dict(b=lambda c: ('SIDING', c, 0), p=lambda c: ('SIDING', c, 3), t=lambda c: ('SIDING', TILE, 5), d=lambda c: ('SIDING', DBR, 0), w=lambda c: ('SIDING', HWOOD, 2)) # b boards, p render, t brown tiles, d dark boards, w upright cedar
def hbody(m, x0, x1, z0, z1, y0, y1, skin, **k): S.body(m, x0, x1, z0, z1, y0, y1, *skin, fr=BRZ, **k)
def hroof(m, x0, x1, z0, z1, y, rise, o, form='gable', axis='x', over=.55, og=.40, infill=None): # slates 91 cm wide in courses of 18 cm, or tiles
    i = len(m.f); S.roof(m, x0, x1, z0, z1, y, rise, over, o.rk, o.rc, form, axis, infill or o.up, og, wood=BRZ, soffit=(.66, .61, .53)); o.rk == 'slate' and shingle(m, i, .25, .37)
def geya(m, x0, x1, z0, z1, yb, yf, o): i = len(m.f); S.shed(m, x0, x1, z0, z1, yb, yf, o.rc, o.rk); o.rk == 'slate' and shingle(m, i, .25, .37); m.lod == 0 and m.cyl((x0, yf - .06, z1 + .06), (x1, yf - .08, z1 + .06), .05, .05, 6, 'METAL', BRZ)
def belt(m, x0, x1, z0, z1, y, sides='flr'): # dark strip between the storeys
    if m.lod < 2: [F(m, c, p).box(*q, y - .07, y + .07, 0, .04, 'METAL', BRZ) for c, p, q in (('f', z1, (x0, x1)), ('b', z0, (-x1, -x0)), ('r', x1, (-z1, -z0)), ('l', x0, (z0, z1))) if c in sides]
def debay(m, a, z, y, w, h, o, skin): # box window standing out by 45 cm under its own little roof
    x0, x1 = a - w / 2 - .12, a + w / 2 + .12; hbody(m, x0, x1, z - .05, z + .45, y - .22, y + h + .10, skin, f=[(a, y, w, h, 'n')], sides='flr'); m.poly([(x0, y - .22, z), (x1, y - .22, z), (x1, y - .22, z + .45), (x0, y - .22, z + .45)], *skin); geya(m, x0 - .08, x1 + .08, z, z + .58, y + h + .42, y + h + .14, SimpleNamespace(rc=BRZ, rk='metal'))
def hporch(m, a, z, o, w=2.1, d=1.15): # tiled steps, and over them f: a deep lintel on a tiled wing wall, p: a slab on slim posts, g: a gabled hood on timber posts, n: nothing (a balcony covers it)
    f = F(m, 'f', z); x0, x1 = a - w / 2, a + w / 2; S.step(m, x0, x1, z + d, (.15, .30), z, FLOOR); k = o.porch; f.lamp(a + .78, 2.05)
    if k in 'fp': m.bx(x0, x1, 2.68, 2.86, z, z + d, *(('METAL', BRZ, 0) if k == 'p' else o.ac), 'b'); m.lod < 2 and m.poly([(x0 + .04, 2.67, z), (x1 - .04, 2.67, z), (x1 - .04, 2.67, z + d - .04), (x0 + .04, 2.67, z + d - .04)], 'SIDING', HWOOD, 2)
    if k == 'f': m.bx(x0, x0 + .20, -.5, 2.68, z, z + d, *o.ac, 'bud')
    if k == 'p' and m.lod < 2: [m.bx(q - .04, q + .04, .1, 2.68, z + d - .12, z + d - .04, 'METAL', BRZ, 0, 'ud') for q in (x0 + .08, x1 - .08)]
    if k == 'g': hroof(m, x0, x1, z - .05, z + d, 2.78, .55, o, 'gable', 'z', .22, .16); m.bx(x0, x1, 2.62, 2.78, z + d - .13, z + d, 'WOOD', HWOOD); m.lod < 2 and [(m.bx(q - .06, q + .06, .1, 2.62, z + d - .13, z + d, 'WOOD', HWOOD, 0, 'ud'), m.bx(q - .05, q + .05, 2.64, 2.78, z, z + d - .13, 'WOOD', HWOOD, 0, 'fb')) for q in (x0 + .07, x1 - .07)]
def hbalc(m, z, a0, a1, y, o, dep=1.05, wash=0, side='lr'): # closed front in one skin of the house, or bronze bars
    F(m, 'f', z).balcony(a0, a1, y, dep, 'panel' if o.bal != 'r' else 'bars', *((o.ac[1], o.ac[2]) if o.bal == 'a' else (BRZ, 0) if o.bal == 'r' else (o.up[1], o.up[2])), wash=wash, side=side)
def works(m, x0, x1, zf, D, top, o): # pipes, meters and machines along the sides; which side carries what depends on the variant
    a, b = (('r', x1), ('l', x0))[::1 if o.k & 1 else -1]; q = D - .7; F(m, *a, zf).kit(f'pipe@.3 meter@.9 gas@{q * .45:.1f} vent@{q * .34:.1f},2.6 ac@{q * .72:.1f} vent@{q * .6:.1f},{top - .5:.1f}', top); F(m, *b, zf).kit(f'pipe@{q:.1f} ac@{q * .4:.1f},{top - .9:.1f} heater@{q * .82:.1f} vent@{q * .55:.1f},2.6' + (' dish@1,4.6' if top > 4 and o.k % 3 == 1 else ''), top)
def hopt(o): o.lo, o.up, o.ac = [HSK[q](c) for q, c in ((o.skin[0], o.c1), (o.skin[1], o.c2), (o.skin[2], o.c1))]; return o # skins of the ground floor, the upper floor and the accent
def hpv(m, x0, x1, zr, yr, sl, n, down=2.0): S.solar(m, x0, x1, zr + .35, yr - .35 * sl + .05, zr + .35 + down, yr - (.35 + down) * sl + .05, n) # panels on the front slope below a ridge at (zr, yr)
HS = dict(skin='bbt', c1=IVO, c2=IVO, rk='slate', rc=HSL, porch='f', bal='u', ann=0, pv=0, up2=2.7)

def hs1(m, o): # about 1990: hipped roof, a lower roof over the entrance, balcony over the living room, box window; annex: room with its own roof
    hopt(o); A_ = o.ann; x0 = -(o.W + A_) / 2; x1 = x0 + o.W; D = o.D; z = -1.0; y1 = 3.12; y2 = y1 + o.up2; dx = x0 + 1.55; g = x0 + o.W * .46; c = (g + x1) / 2; e = (x0 + g) / 2; lv = o.W * .54 - 1.5; q = D + z
    hbody(m, x0, x1, -D, z, .45, y1, o.lo, f=[(dx, .45, 1.0, 2.15, 'D'), (dx + 1.35, 1.0, .5, 1.4, 'n')] + ([] if o.deb else [(c, .5, lv, 2.05, 's')]), b=[(x0 + 1.6, 1.2, 1.2, .9, 'g'), (0, 1.4, .7, .7, 'g'), (x1 - 1.8, .9, 1.7, 1.2, 's')], l=[(2.0, 1.4, .6, .9, 'g'), (q - 1.6, 1.2, 1.2, 1.0, 'g')], r=[] if A_ else [(1.7, 1.0, 1.7, 1.2, 's'), (q - 1.8, 1.3, 1.2, .9, 'g')])
    hbody(m, x0, x1, -D, z, y1, y2, o.up, f=[(e, y1 + .95, 1.7, 1.15, 'sr'), (c, y1 + .22, lv, 1.95, 's')], b=[(x0 + 1.8, 4.05, 1.2, 1.1, 'h'), (x1 - 1.8, 4.05, 1.7, 1.1, 'sr')], l=[(2.2, 4.05, 1.2, 1.1, 'h'), (q - 1.7, 4.2, .7, .9, 'h')], r=[(2.0, 4.05, 1.2, 1.1, 'h'), (q - 2, 4.05, 1.2, 1.1, 'h')]); belt(m, x0, x1, -D, z, y1); S.base(m, x0, x1, -D, z)
    B = q / 2; hroof(m, x0, x1, -D, z, y2, B * o.pitch, o, o.form); geya(m, x0 - .4, g + .05, z - .02, z + 1.1, y1 + .50, y1 + .06, o); hbalc(m, z, g + .1, x1 - .02, y1 + .12, o, 1.1, .7 if o.k in (0, 3) else 0); o.deb and debay(m, c, z, .85, lv, 1.6, o, o.ac)
    hporch(m, dx, z, SimpleNamespace(**{**vars(o), 'porch': 'n'})); m.lod < 2 and [m.bx(p - .06, p + .06, .1, 3.02, z + .86, z + .98, 'WOOD', HWOOD, 0, 'ud') for p in (x0 + .1, g - .15)]
    if A_: h = 2.85; hbody(m, x1, x1 + A_, -D + 1.2, z - .7, .45, h, o.lo, f=[(x1 + A_ / 2, .5, A_ - 1.1, 2.0, 's')], r=[(2, 1.1, 1.7, 1.2, 's')], b=[(x1 + A_ / 2, 1.2, 1.2, 1, 'g')], sides='fbr'); S.base(m, x1, x1 + A_, -D + 1.2, z - .7); hroof(m, x1 + .02, x1 + A_, -D + 1.2, z - .7, h, (q - .5 - 1.4) / 2 * o.pitch, o, 'gable', 'x', .4, .3, o.lo)
    o.pv and hpv(m, x0 + 2.6, x1 - 2.6, z - B, y2 + B * o.pitch, o.pitch, 4, 1.7); works(m, x0, x1 + A_, z - (.7 if A_ else 0), D - .8, 2.6 if A_ else y2 - .3, SimpleNamespace(k=o.k | 1 if A_ else o.k)); F(m, 'f', z).bracket(x0 + .5, y2 - .5); o.k in (0, 2) and S.antenna(m, x1 - 3, y2 + B * o.pitch - .3, z - B)
    centred(m, x0, x1 + A_, D); m.boxes = [((x0 + x1) / 2, (z - D) / 2, o.W / 2, q / 2, -2.5, y2 + .8)] + ([(x1 + A_ / 2, (z - .7 - D + 1.2) / 2, A_ / 2, (q - 1.9) / 2, -2.5, 3.6)] if A_ else [])
family('hohs1', hs1, 'low', 'hs,house', dict(HS, W=9.2, D=8.8, form='hip', pitch=.48, deb=0),
    dict(), dict(mir=1, form='gable', deb=1, skin='tbt', bal='a', c2=IVO3), dict(ann=3.4, rk='tile', rc=HSL2, c1=IVO2, c2=IVO, skin='ppt', tag=',large'), dict(mir=1, W=8.4, rk='tile', skin='bbd', bal='r', c1=IVO3, c2=IVO3, tag=',small'), dict(W=10.0, form='iri', rk='tile', skin='tpt', deb=1, D=9.2, pitch=.55), dict(mir=1, ann=3.0, form='gable', c1=IVO2, c2=IVO3, bal='a', pv=1, tag=',large'))

def hs2(m, o): # about 1998: gable to the street, a balcony across the whole front, brown tiles below, entrance under the balcony
    hopt(o); X = o.W / 2; D = o.D; z = -1.3; y1 = 3.12; y2 = y1 + o.up2; q = D + z; dx = -X + 1.35; c = (dx + 1.1 + X) / 2; lv = X - dx - 2.0; R = X * o.pitch
    hbody(m, -X, X, -D, z, .45, y1, o.lo, f=[(dx, .45, 1.0, 2.15, 'D'), (c, .5, lv, 2.05, 's')], b=[(-X + 1.6, 1.2, 1.2, .9, 'g'), (X - 1.7, .9, 1.7, 1.2, 's')], l=[(2.2, 1.0, .5, 1.4), (q * .55, 1.4, .7, .7, 'g'), (q - 1.5, 1.2, 1.2, 1, 'g')], r=[(1.9, 1.0, 1.7, 1.2, 's'), (q - 2.2, 1.0, 1.7, 1.2, 's')])
    hbody(m, -X, X, -D, z, y1, y2, o.up, f=[(-X * .48, y1 + .22, X * .72, 1.95, 's'), (X * .48, y1 + .22, X * .72, 1.95, 's')], b=[(-1.6, 4.05, 1.2, 1.1, 'h'), (1.7, 4.05, 1.2, 1.1, 'h')], l=[(2.0, 4.05, 1.2, 1.1, 'h'), (q - 2.4, 4.2, .7, .9, 'h')], r=[(2.4, 4.05, 1.7, 1.1, 'sr'), (q - 2.0, 4.05, 1.2, 1.1, 'h')]); belt(m, -X, X, -D, z, y1, 'lr'); S.base(m, -X, X, -D, z)
    f = F(m, 'f', z); hroof(m, -X, X, -D, z, y2, R, o, 'gable' if o.form != 'hip' else 'hip', 'z', .55, .75); hbalc(m, z, -X, X if o.full else X * .25, y1 + .12, o, 1.2, .6 if o.k in (1, 4) else 0)
    if o.form != 'hip' and m.lod < 2: [f.box(a - .035, a + .035, y2 + R * .38, y2 + R * .38 + .62, 0, .04, 'METAL', BRZ) for a in ((-.18, 0, .18) if o.k & 1 else (0,))]; f.box(-.30, .30, y2 + R * .38 - .03, y2 + R * .38 + .03, .0, .05, 'METAL', BRZ)
    m.lod < 2 and [m.bx(s * X - (.10 if s > 0 else 0), s * X + (.10 if s < 0 else 0), -.5, y1 - .04, z, z + 1.2, *o.lo, 'bu') for s in ((-1, 1) if o.wing else (-1,))]; hporch(m, dx + .1, z, SimpleNamespace(**{**vars(o), 'porch': 'n' if o.full or X * .25 > dx + 1 else 'p'}), 2.0, 1.15)
    if o.slat: S.slats(f, dx + .74, dx + 1.10, .45, y1 - .1, .12, .12, .045, HWOOD)
    works(m, -X, X, z, D - 1.2, y2 - .3, o); f.bracket(X - .4, y2 - .3); o.k in (0, 5) and S.antenna(m, 0, y2 + R - .2, -D + 2.5); centred(m, -X, X, D); m.boxes = [(0, (z - D) / 2, X, q / 2, -2.5, y2 + .8)]
family('hohs2', hs2, 'low', 'hs,house,small', dict(HS, W=7.6, D=10.4, form='gable', pitch=.46, skin='tbt', full=1, wing=1, slat=0),
    dict(), dict(mir=1, skin='bpd', c1=IVO2, c2=IVO, bal='a', slat=1, wing=0), dict(form='hip', rk='tile', rc=HSL2, skin='tpt', bal='r', c2=IVO3, wing=0), dict(mir=1, W=8.6, D=9.4, full=0, skin='bbt', bal='a', c1=IVO3, c2=IVO3), dict(W=7.0, skin='dbd', slat=1, pitch=.62, c2=IVO), dict(mir=1, W=8.2, skin='tbt', c2=IVO2, rk='tile', bal='r', pitch=.50))

def hs3(m, o): # about 1995: two wings, entrance in the corner between them under the balcony, box window in the front gable
    hopt(o); X = o.W / 2; D = o.D; ww = o.wing; z = -.5; zm = -2.5; y1 = 3.12; y2 = y1 + o.up2; a = -X + ww / 2; w1 = -X + ww; q = D + zm; dx = w1 + 1.0; c = (dx + .8 + X) / 2; lv = X - dx - 1.4
    hbody(m, -X, X, -D, zm, .45, y1, o.lo, f=[(dx, .45, 1.0, 2.15, 'D'), (c, .5, lv, 2.05, 's')], b=[(-X + 1.8, 1.2, 1.2, .9, 'g'), (.2, 1.4, .7, .7, 'g'), (X - 1.8, .5, 1.7, 2.0, 's')], r=[(1.8, 1.0, 1.7, 1.2, 's'), (q - 1.6, 1.3, 1.2, .9, 'g')], l=[(q - 1.5, 1.3, 1.2, .9, 'g')])
    hbody(m, -X, X, -D, zm, y1, y2, o.up, f=[(c - .3, y1 + .22, lv, 1.95, 's')], b=[(-X + 1.8, 4.05, 1.7, 1.1, 'sr'), (X - 1.8, 4.05, 1.2, 1.1, 'h')], r=[(1.9, 4.05, 1.2, 1.1, 'h'), (q - 1.8, 4.2, .7, .9, 'h')], l=[(q - 1.5, 4.05, 1.2, 1.1, 'h')])
    G_ = o.ac if o.tower else o.lo; U_ = o.ac if o.tower else o.up; hbody(m, -X, w1, zm - .05, z, .45, y1, G_, f=[] if o.deb else [(a, .9, ww - 1.6, 1.6, 's')], l=[(1.2, 1.0, .5, 1.4)], sides='flr'); hbody(m, -X, w1, zm - .05, z, y1, y2, U_, f=[(a, y1 + .75, ww - 1.6, 1.35, 'sr')], l=[(1.2, 4.05, .5, 1.1)], sides='flr'); S.base(m, -X, X, -D, zm); S.base(m, -X, w1, zm, z); belt(m, w1, X, -D, zm, y1, 'r'); o.tower or belt(m, -X, w1, zm, z, y1, 'fl')
    g = ww / 2 * o.pitch; B = q / 2; hroof(m, -X, X, -D, zm, y2, B * o.pitch, o, o.form); hroof(m, -X, w1, -D / 2 - .5, z, y2, g, o, 'hip' if o.form == 'hip' else 'gable', 'z', .5, .45, U_); o.deb and debay(m, a, z, .9, ww - 1.6, 1.5, o, o.lo)
    hbalc(m, zm, w1 + .02, X - (0 if o.k & 1 else .9), y1 + .12, o, 1.35, .6 if o.k == 2 else 0, 'r'); hporch(m, dx + .1, zm, SimpleNamespace(**{**vars(o), 'porch': 'n'}), 2.0, 1.4); m.lod < 2 and m.bx(X - 1.1, X - .98, -.4, y1, zm + 1.2, zm + 1.32, 'METAL', BRZ, 0, 'ud')
    o.pv and hpv(m, 0, X - 1.2, zm - B, y2 + B * o.pitch, o.pitch, 4, 1.8); works(m, -X, X, zm, D - 2.4, y2 - .3, SimpleNamespace(k=1)); F(m, 'f', z).bracket(-X + .4, y2 - .4); centred(m, -X, X, D); m.boxes = [(0, (zm - D) / 2, X, q / 2, -2.5, y2 + .8), (a, (zm + z) / 2, ww / 2, (z - zm) / 2, -2.5, y2 + .8)]
family('hohs3', hs3, 'low', 'hs,house', dict(HS, W=10.2, D=9.8, wing=3.9, form='gable', pitch=.50, deb=1, tower=0),
    dict(), dict(mir=1, form='hip', skin='tbt', c2=IVO3, deb=0, bal='a'), dict(tower=1, skin='ppt', c1=IVO, deb=0, W=9.6), dict(mir=1, rk='tile', rc=HSL2, skin='bbt', c1=IVO2, c2=IVO2, form='hip'), dict(tower=1, skin='bbd', c1=IVO3, c2=IVO3, pv=1, deb=0, W=11.0, tag=',large'), dict(mir=1, wing=4.4, W=11.2, skin='tpt', rk='tile', c2=IVO, bal='r', pitch=.56, tag=',large'))

def hs4(m, o): # one storey under a broad roof: gabled or hipped entrance bay, wide glass doors on a veranda of boards
    hopt(o); X = o.W / 2; D = o.D; z = -1.5; h = 3.05; q = D + z; ww = o.wing; a = -X + 1.0 + ww / 2; w0, w1 = a - ww / 2, a + ww / 2; v0, v1 = w1 + .5, X - .4; n = 2; w = (v1 - v0) / n; B = q / 2
    hbody(m, -X, X, -D, z, .45, h, o.lo, f=[(v0 + w * (k + .5), .5, w - .6, 2.05, 's' if k or not o.k & 1 else '') for k in range(n)], b=[(-X + 1.8, 1.2, 1.7, 1.1, 's'), (-1.0, 1.4, .7, .7, 'g'), (1.6, .5, .9, 2.0, 'D'), (X - 1.8, 1.2, 1.7, 1.1, 's')], l=[(1.8, 1.2, 1.2, 1.1, 's'), (q - 2, 1.3, 1.2, .9, 'g')], r=[(2, 1.0, 1.7, 1.3, 's'), (q - 2, 1.2, 1.7, 1.1, 's')]); S.base(m, -X, X, -D, z)
    hbody(m, w0, w1, z - .05, z + .75, .45, h, o.ac, f=[(a, .45, 1.2, 2.15, 'D'), (a + 1.02, .7, .3, 1.7, 'n')], sides='flr'); S.base(m, w0, w1, z - .05, z + .75); hroof(m, -X, X, -D, z, h, B * o.pitch, o, o.form, 'x', .85, .55); hroof(m, w0, w1, z - 2.2, z + .75, h, ww / 2 * o.pitch, o, 'gable', 'z', .4, .7, o.up); S.step(m, a - 1.0, a + 1.0, 0, (.15, .30), z + .75, FLOOR); F(m, 'f', z + .75).lamp(a - .95, 2.05)
    m.bx(v0 - .2, v1 + .2, .30, .42, z, z + 1.05, 'WOOD', HWOOD, 0, 'b'); m.lod == 0 and ([m.bx(v0 - .2, v1 + .2, .419, .424, z + k * .13, z + k * .13 + .012, 'WOOD', DBR, 0, 'dlr') for k in range(1, 8)], [m.bx(p - .05, p + .05, -.4, .30, z + .9, z + 1.0, 'WOOD', BRZ, 0, 'ud') for p in lin(v0, v1, 4)], m.bx((v0 + v1) / 2 - .6, (v0 + v1) / 2 + .6, -.4, .18, z + 1.05, z + 1.42, 'STONE', (.62, .60, .56), 1, 'db'))
    if o.loft and m.lod < 2: y = h + B * o.pitch * .42; hbody(m, 1.2, 3.8, z - B * .95, z - B * .45, y, y + .95, o.up, f=[(2.5, y + .22, 1.7, .6, 'n')], sides='flr'); geya(m, 1.0, 4.0, z - B * 1.02, z - B * .45 + .3, y + 1.28, y + .98, o)
    o.pv and hpv(m, w1 + .8, X - .8, z - B, h + B * o.pitch, o.pitch, 5, 2.2); works(m, -X, X, z, D - 1.4, 2.7, o); F(m, 'l', -X, z).bracket(F(m, 'l', -X, z).t(.6), 2.8); centred(m, -X, X, D); m.boxes = [(0, (z - D) / 2, X, q / 2, -2.5, h + 1), (a, z + .37, ww / 2, .37, -2.5, h + .4), ((v0 + v1) / 2, z + .52, (v1 - v0) / 2 + .2, .52, -.5, .42)]
family('hohs4', hs4, 'low', 'hs,house,single', dict(HS, W=12.4, D=9.6, wing=3.2, form='gable', pitch=.42, loft=0, skin='bbt'),
    dict(), dict(mir=1, form='hip', rk='tile', skin='pbt', c1=IVO3, pitch=.46), dict(skin='pbw', c1=IVO, loft=1, pitch=.50, W=11.6), dict(mir=1, rk='tile', rc=HSL2, form='iri', skin='pbd', c1=IVO2, c2=IVO2, W=13.4, tag=',large'), dict(skin='dbw', c2=IVO, pv=1, pitch=.36), dict(mir=1, form='hip', skin='bbd', c1=IVO, W=11.2, D=9.0))

def hs5(m, o): # about 2012: plain cube under a single slope, dark or cedar entrance bay with upright slats, narrow windows, balcony cut into a corner
    hopt(o); X = o.W / 2; D = o.D; z = -1.1; y1 = 3.12; y2 = y1 + o.up2; q = D + z; e1 = -X + o.bay; dx = -X + o.bay * .42; c = (e1 + X) / 2; lv = X - e1 - 1.3; o.sh, o.ed = o.rc, ('METAL', BRZ); b = o.bay
    hbody(m, e1, X, -D, z, .45, y1, o.lo, f=[(c, .5, lv, 2.05, 's')], b=[(X - 1.7, .9, 1.7, 1.2, 's'), (e1 + .9, 1.4, .7, .7, 'g')], r=[(1.9, 1.7, 1.7, .6), (q - 2, 1.2, 1.2, 1.1, 's')], sides='fbr'); hbody(m, e1, X, -D, z, y1, y2, o.up, f=[(c, y1 + .22, lv, 1.95, 's')], b=[(X - 1.8, 4.1, 1.2, 1.1, 'h'), (e1 + 1, 4.1, .7, .9)], r=[(1.6, 3.8, .5, 1.4), (2.5, 3.8, .5, 1.4), (q - 2, 4.1, 1.2, 1.1, 'h')], sides='fbr')
    hbody(m, -X, e1, -D, z + .25, .45, y2, o.ac, f=[(dx, .45, 1.0, 2.15, 'D')] + [(-X + b * p, y1 + .7, .5, 1.3, 'n') for p in ((.3, .7) if o.k & 1 else (.5,))], l=[(2, 3.8, .5, 1.4), (q * .6, 1.4, .7, .7, 'g'), (q - 1.6, 4.1, 1.2, 1, 'h')], b=[(-X + b / 2, 4.1, .7, .9)]); m.lod < 2 and (m.poly([(e1, .45, z), (e1, .45, z + .25), (e1, y2, z + .25), (e1, y2, z)][::-1], *o.ac), belt(m, e1, X, -D, z, y1, 'fr')); S.base(m, -X, X, -D, z)
    prof = [(0, 0), (1, o.rise)] if o.ro == 'back' else [(0, o.rise), (1, 0)] if o.ro == 'front' else [(0, 0), (.62, o.rise), (.62001, o.rise * .55), (1, 0)]
    i = len(m.f); croof(m, -X, X, -D, z, y2, prof if o.ro != 'split' else [(0, 0), (.5, o.rise), (1, .0)], o.up, o, 'x' if o.ro != 'side' else 'z', .55, .35, .16, ('METAL', o.rc) if o.metal else None); m.poly([(-X, y2 + .001, z + .25), (e1, y2 + .001, z + .25), (e1, y2 + .001, z), (-X, y2 + .001, z)], 'METAL', BRZ)
    f = F(m, 'f', z); hbalc(m, z, e1 + .02, X, y1 + .12, o, 1.0, 0, 'r'); hporch(m, dx + .15, z + .25, o, min(2.0, b - .2), .85); o.slat and S.slats(F(m, 'f', z + .25), dx + .72, -X + b - .06, .45, y2 - .25, .11, .13, .045, HWOOD)
    if o.pv: n = 6; k = -o.rise / q; ya = lambda t: y2 + .16 + (o.rise * t / q if o.ro == 'back' else o.rise * (1 - t / q)); m.w = 2; S.solar(m, -X + .6, X - .6, z - q + .8, ya(q - .8) + .04, z - .8, ya(.8) + .04, n) if o.ro == 'back' else None; m.w = 1
    works(m, -X, X, z, D - 1.0, y2 - .3, o); F(m, 'r', X, z).bracket(F(m, 'r', X, z).t(.4), y2 - .4); centred(m, -X, X, D); m.boxes = [(0, (z - D) / 2, X, q / 2, -2.5, y2 + .6)]
family('hohs5', hs5, 'low', 'hs,house,small,late', dict(HS, W=8.4, D=8.9, bay=2.9, ro='back', rise=1.25, skin='ppd', c1=IVO3, c2=IVO3, slat=1, porch='p', metal=1, rc=(.095, .088, .084)),
    dict(pv=1), dict(mir=1, ro='front', skin='bbw', c1=IVO, c2=IVO, slat=0, rise=1.0), dict(ro='split', W=9.0, skin='ppt', metal=0, rise=1.5, porch='f', slat=0, c1=IVO, c2=IVO), dict(mir=1, W=7.8, bay=2.6, skin='dpd', bal='a', c2=IVO), dict(ro='front', skin='tpw', bal='r', slat=0, W=9.2, bay=3.2, c2=IVO2, rise=1.1), dict(mir=1, ro='split', skin='bbd', c1=IVO2, c2=IVO2, metal=0, rise=1.7, W=8.8))

def hs6(m, o): # two generations under one roof: two front doors side by side, long balcony, two small gables over the front
    hopt(o); X = o.W / 2; D = o.D; z = -1.2; y1 = 3.12; y2 = y1 + o.up2; q = D + z; B = q / 2; s1 = X * .62
    hbody(m, -X, X, -D, z, .45, y1, o.lo, f=[(-1.35, .45, 1.0, 2.15, 'D'), (1.35, .45, 1.0, 2.15, 'D'), (-s1, .5, 2.6, 2.05, 's'), (s1, .5, 2.6, 2.05, 's')], b=[(p, 1.2, 1.2, 1, 'g') for p in (-X + 1.8, -1.2, 1.2)] + [(X - 2, .9, 1.7, 1.2, 's')], l=[(2, 1, 1.7, 1.2, 's'), (q - 2, 1.3, .7, .7, 'g')], r=[(2, 1, 1.7, 1.2, 's'), (q - 2, 1.3, .7, .7, 'g')])
    hbody(m, -X, X, -D, z, y1, y2, o.up, f=[(-s1, y1 + .22, 2.6, 1.95, 's'), (0, y1 + .9, 1.7, 1.2, 's'), (s1, y1 + .22, 2.6, 1.95, 's')], b=[(p, 4.05, 1.2, 1.1, 'h') for p in (-X + 2, 0, X - 2)], l=[(2.2, 4.05, 1.2, 1.1, 'h'), (q - 2, 4.05, 1.2, 1.1, 'h')], r=[(2.2, 4.05, 1.2, 1.1, 'h'), (q - 2, 4.05, 1.2, 1.1, 'h')]); belt(m, -X, X, -D, z, y1); S.base(m, -X, X, -D, z)
    hroof(m, -X, X, -D, z, y2, B * o.pitch, o, o.form); o.gab and [hroof(m, p - 1.9, p + 1.9, z - 2.6, z + .02, y2, 1.9 * o.pitch, o, 'gable', 'z', .4, .5) for p in ((-s1, s1) if o.gab > 1 else (s1,))]
    if o.long: hbalc(m, z, -X, X, y1 + .12, o, 1.1, .35)
    else: [hbalc(m, z, *((p - 1.6, p + 1.6)), y1 + .12, o, 1.05, .6 if p > 0 else 0) for p in (-s1, s1)]
    n = SimpleNamespace(**{**vars(o), 'porch': 'n' if o.long else 'p'}); hporch(m, 0, z, n, 4.2, 1.1); F(m, 'f', z).lamp(-.55, 2.05, real=None); m.lod < 2 and m.bx(-.06, .06, .3, 2.68, z, z + .95, *o.ac, 'bd')
    works(m, -X, X, z, D - 1.1, y2 - .3, o); F(m, 'f', z).bracket(-X + .4, y2 - .4); o.k in (0, 3) and S.antenna(m, 1, y2 + B * o.pitch - .3, z - B); centred(m, -X, X, D); m.boxes = [(0, (z - D) / 2, X, q / 2, -2.5, y2 + .8)]
family('hohs6', hs6, 'low', 'hs,house,large', dict(HS, W=12.8, D=9.4, form='hip', pitch=.46, gab=0, long=0),
    dict(), dict(mir=1, form='gable', gab=2, skin='tbt', c2=IVO3), dict(rk='tile', rc=HSL2, long=1, skin='ppt', c1=IVO2, bal='a'), dict(mir=1, form='gable', gab=1, skin='bbd', bal='a', c1=IVO3, c2=IVO3, W=12.0), dict(rk='tile', form='iri', skin='tpt', c2=IVO, bal='r', W=13.4, pitch=.54), dict(mir=1, form='gable', long=1, skin='bbt', c1=IVO, c2=IVO2, W=12.0, D=9.0))

# ============================================================ 5) plots. Pieces of a run lie along x from -1 to 1 (2 m) or -2 to 2 (4 m) and join end to end; gates are pieces of the same run, pillars stand on its joints
def part(name, make, tags, hx, hz, boxes=None, breaks=0, lim=(2400, 290), **k):
    def f(m, o): make(m, m.lod); m.hx, m.hz = hx, hz; m.boxes = boxes
    put('ho' + name, f, 'prop', tags, None, lim, 2, True, breaks, (45, 170, 600), **k)
IRONG, RB, CDR, GREY = (.030, .034, .032), (.40, .33, .22), (.36, .215, .115), (.52, .52, .49)
def pillar(m, x, z, w, h, mat, col, par, cap, over=.05, peak=.10): # with a cap that runs up to a point
    m.bx(x - w, x + w, -.6, h, z - w, z + w, mat, col, par, 'ud'); c = w + over; m.bx(x - c, x + c, h, h + .08, z - c, z + c, *cap); T = (x, h + .08 + peak, z); q = [(x - c, h + .08, z + c), (x + c, h + .08, z + c), (x + c, h + .08, z - c), (x - c, h + .08, z - c)]; [m.poly([q[k], q[(k + 1) % 4], T], *cap) for k in range(4)]
def letter(m, l, col, H, wood=None, roof=None): # letter box on a post
    w = wood or ('METAL', IRONG); m.bx(-.035, .035, -.4, H, -.035, .035, *w, 0, 'ud'); m.bx(-.14, .14, H, H + .30, -.19, .19, *(wood or ('METAL', col))); f = F(m, 'f', .19); f.box(-.10, .10, H + .20, H + .23, 0, .012, 'METAL', (.012, .012, .013)); l == 0 and f.box(-.07, .07, H + .06, H + .12, 0, .010, 'METAL', (.62, .48, .22))
    for k in (1, -1): m.poly([(k * .19, H + .285, .24), (k * .19, H + .285, -.24), (0, H + .40, -.24), (0, H + .40, .24)][::k], *(roof or ('METAL', col))); m.poly([(k * .19, H + .27, .24), (k * .19, H + .27, -.24), (0, H + .385, -.24), (0, H + .385, .24)][::-k], *(roof or ('METAL', col)))
    [m.poly([(-.14 * k, H + .299, z), (.14 * k, H + .299, z), (0, H + .37, z)], *(wood or ('METAL', col))) for z, k in ((.188, 1), (-.188, -1))]
BLK, HAL = (.60, .565, .505), (.115, .092, .076)
def hswall(m, l): # two courses of split block under a low fence of bronze aluminium
    m.bx(-1, 1, -.7, .42, -.07, .07, 'CONCRETE', BLK, 0, 'dlr'); m.bx(-1, 1, .42, .47, -.09, .09, 'CONCRETE', tuple(c * .85 for c in BLK), 0, 'lr'); m.bx(-1, 1, .98, 1.02, -.025, .025, 'METAL', HAL, 0, 'lr'); m.bx(-1, 1, .54, .57, -.02, .02, 'METAL', HAL, 0, 'lr'); n = 16 if l == 0 else 5
    for k in range(n): x = -1 + 2 * (k + .5) / n; m.bx(x - .014 * (1 if l == 0 else 2), x + .014 * (1 if l == 0 else 2), .50, .98, -.012, .012, 'METAL', HAL, 0, 'ud')
    m.bx(-.03, .03, .42, 1.0, -.03, .03, 'METAL', HAL, 0, 'ud'); l == 0 and [m.bx(-1, 1, .195, .205, s * .0705 - .001, s * .0705 + .001, 'CONCRETE', tuple(c * .5 for c in BLK), 0, 'lrud') for s in (-1, 1)]
def hspost(m, l): # gate post of brown tiles with a letter slot, bell, name plate and lamp, a shrub at its foot
    m.bx(-.55, .55, -.6, 1.45, -.11, .11, 'SIDING', TILE, 5, 'd'); m.bx(-.58, .58, 1.45, 1.50, -.14, .14, 'CONCRETE', BLK); f = F(m, 'f', .11); f.box(-.38, .02, .92, 1.18, 0, .03, 'METAL', (.42, .39, .35)); f.box(-.34, -.02, 1.11, 1.13, .03, .036, 'METAL', DBR); f.box(.16, .42, 1.02, 1.18, 0, .025, 'STONE', (.82, .80, .76), 1); f.box(.24, .34, .80, .95, 0, .03, 'METAL', (.5, .48, .45)); f.box(.10, .46, 1.29, 1.33, 0, .09, 'METAL', BRZ); f.box(.13, .43, 1.275, 1.29, .02, .08, 'EMISSIVE', GOLD, 70); m.lights = [(.28, 1.15, .45, 8, 5.2, 2.4, 6, .10)]
    S.leaves(m, (-.25, .18, .36), (.34, .26, .22), 26, .10, (.36, .46, .25), 3)
def hscarport(m, l): S.carport(m); m.lights = []; m.f = [(f[0], f[1], HAL if f[2] == (.42, .42, .42) else f[2]) + tuple(f[3:]) for f in m.f]
def hsdrive(m, l): # 3 x 5 m of cast concrete, parted by joints with grass
    for k in range(3): m.bx(-1.42, 1.42, -.45, .045, -2.45 + k * 1.66, -.86 + k * 1.66, 'CONCRETE', (.50, .475, .435), 0, 'd')
def hsveg(m, l): # kitchen garden: three beds with leeks, cabbages and beans on canes
    r = random.Random(5); m.bx(-1.8, 1.8, -.3, .05, -1.3, 1.3, 'SOIL' if 'SOIL' in MAT else 'BARK', (.30, .22, .16), 0, 'd')
    for k, x in enumerate((-1.2, 0, 1.2)):
        m.bx(x - .42, x + .42, .05, .16, -1.2, 1.2, 'BARK', (.26, .185, .13), 0, 'd')
        if k == 0: [S.leaves(m, (x + (.18 if i & 1 else -.18), .27, -1.0 + i * .29), (.17, .13, .17), 7, .10, (.44, .56, .34), i) for i in range(8 if l == 0 else 4)]
        if k == 1: [m.poly([(x + e - .02, .14, z), (x + e + .02, .14, z), (x + e + d, .62, z + d)], 'LEAF', (.26, .40, .22)) for z in lin(-1.1, 1.1, 14 if l == 0 else 6) for e in (-.2, .15) for d in (-.10, .02, .12)]
        if k == 2: [m.cyl((x + s * .34, .1, z), (x - s * .04, 1.75, z), .010, .010, 4, 'WOOD', (.52, .44, .24)) for z in lin(-1.0, 1.0, 5) for s in (-1, 1)]; m.cyl((x, 1.68, -1.1), (x, 1.68, 1.1), .010, .010, 4, 'WOOD', (.52, .44, .24)); [S.leaves(m, (x, .85, z), (.20, .55, .18), 16, .10, (.32, .46, .22), int(z * 9) + 40) for z in (-.8, 0, .8)]
part('hswall', hswall, 'hs,wall,run2', 1, .10); part('hspost', hspost, 'hs,pillar', .6, .5, [(0, 0, .55, .12, -.5, 1.5)]); part('hscarport', hscarport, 'hs,garden,carport', 1.5, 2.6, [(-1.36, -1.7, .07, .07, -.4, 2.3), (-1.36, 1.7, .07, .07, -.4, 2.3)]); part('hsdrive', hsdrive, 'hs,garden,drive', 1.45, 2.5, []); part('hsveg', hsveg, 'hs,garden,beds', 1.8, 1.3, [])

def jpwall(m, l): T.tilewall(m, l, fr('f', 0), -1, 1, 1.55, PLA)
def jpgate(m, l): # roofed gate with two barred leaves in a piece of the plaster wall
    [T.tilewall(m, l, fr('f', 0), *q, 1.55, PLA) for q in ((-2, -1.36), (1.36, 2))]; m.w = 3; T.gateroof(m, l, 0, 0, 1.25, 2.45, 1.05, T1, TK); m.w = 1
    for s in (-1, 1): a0, a1 = sorted((s * .01, s * 1.17)); m.bx(a0, a1, .08, .95, -.03, .03, 'SIDING', TB, 2); [m.bx(a0, a1, y, y + .09, -.04, .04, 'WOOD', TK) for y in (.95, 1.78)]; [m.bx(q - .02, q + .02, 1.04, 1.78, -.02, .02, 'WOOD', TK, 0, 'ud') for q in lin(a0 + .03, a1 - .03, 9 if l == 0 else 5)]
    lantern(m, l, .0, 2.12, .42, .16, .40, GOLD, 46); m.lights = [(0, 1.8, .75, *P1, 10, .18)]
def jpbamboo(m, l): m.add(T.pbamboo(l))
def jpsteps(m, l): # stepping stones, 4 m along z
    r = random.Random(71)
    for k in range(6): x, z, a = r.uniform(-.13, .13) + (.16 if k & 1 else -.16), -1.67 + k * .667, r.uniform(.25, .31); n = 9 if l == 0 else 6; e = r.uniform(.8, 1.0); q = [(x + cos(2 * pi * i / n) * a * r.uniform(.92, 1.06), z - sin(2 * pi * i / n) * a * e) for i in range(n)]; m.mesh([(u, -.12, v) for u, v in q] + [(u, .045, v) for u, v in q] + [(x + (u - x) * .88, .062, z + (v - z) * .88) for u, v in q], [(i + j * n, (i + 1) % n + j * n, (i + 1) % n + (j + 1) * n, i + (j + 1) * n) for j in (0, 1) for i in range(n)] + [tuple(range(2 * n, 3 * n))], 'ROCK', dye(GREY, r.uniform(.9, 1.1)), 0, False)
def boulder(m, x, z, a, h, r, l): # flat-topped stone
    n = 8 if l == 0 else 5; o = r.uniform(0, 1); g = dye(GREY, r.uniform(.8, 1.08)); R = [[(x + cos(o + 2 * pi * i / n) * a * k * r.uniform(.88, 1.1), y * h, z - sin(o + 2 * pi * i / n) * a * k * r.uniform(.8, 1.0)) for i in range(n)] for y, k in ((-.6, .95), (.45, 1.02), (.85, .8), (1, .45))]
    m.mesh(sum(R, []), [(i + j * n, (i + 1) % n + j * n, (i + 1) % n + (j + 1) * n, i + (j + 1) * n) for j in range(3) for i in range(n)] + [tuple(range(3 * n, 4 * n))], 'ROCK', g, 0, False)
def jppond(m, l): # small pond edged with boulders; the water stands just above the lawn, since the ground cannot be cut
    r = random.Random(72); n = 20 if l == 0 else 11; E = [(cos(t) * (1.55 + .22 * sin(2 * t + .6)), -sin(t) * (1.02 + .16 * cos(3 * t))) for t in (2 * pi * k / n for k in range(n))]; m.w = 9; m.poly([(x, .055, z) for x, z in E], 'WATER'); m.w = 1; [boulder(m, x * 1.06, z * 1.06, r.uniform(.24, .36), r.uniform(.15, .34), r, l) for x, z in E]
    if l == 0:
        for k in range(5): x, z, a = r.uniform(-.9, .9), r.uniform(-.5, .5), r.uniform(0, 6.28); d = V(cos(a), 0, sin(a)); w = V(-d.z, 0, d.x); c = V(x, .058, z); m.poly([c + d * .17, c - w * .045 + d * .04, c - d * .13, c + w * .045 + d * .04][::1 if (d.cross(w)).y < 0 else -1], 'SIDING', ((.85, .30, .06), (.80, .76, .68))[k & 1], 6)
        S.leaves(m, (-1.75, .42, -.75), (.42, .40, .36), 60, .24, (.24, .33, .17), 5); S.leaves(m, (1.70, .30, .62), (.32, .28, .30), 40, .20, (.27, .36, .19), 6)
def jpgravel(m, l): # raked gravel 4 x 3 m in a timber edge with three stones and moss
    m.poly([(-1.95, .035, 1.45), (1.95, .035, 1.45), (1.95, .035, -1.45), (-1.95, .035, -1.45)], 'SAND', (.66, .65, .61)); [m.bx(*q, 'WOOD', TK, 0, 'd') for q in ((-2, 2, -.2, .075, 1.43, 1.5), (-2, 2, -.2, .075, -1.5, -1.43), (-2, -1.93, -.2, .075, -1.43, 1.43), (1.93, 2, -.2, .075, -1.43, 1.43))]; r = random.Random(73); [boulder(m, *q, r, l) for q in ((-.85, -.45, .46, .62), (-.25, -.72, .30, .34), (1.05, .45, .36, .28))]
    l == 0 and [m.bx(-1.92, 1.92, .035, .044, z - .02, z + .02, 'SAND', (.58, .57, .53), 0, 'dlr') for z in lin(-1.3, 1.3, 13) if not -1.1 < z < .0 and not .1 < z < .85]
    S.leaves(m, (-1.0, .16, .05), (.42, .12, .24), 46 if l == 0 else 8, .14 if l == 0 else .3, (.26, .34, .14), 9)
part('jpwall', jpwall, 'jp,wall,run2', 1, .49, [(0, 0, 1, .22, -.5, 1.8)]); part('jpgate', jpgate, 'jp,gate,run4', 2, .9, [(-1.65, 0, .35, .22, -.5, 1.8), (1.65, 0, .35, .22, -.5, 1.8), (0, 0, 1.25, .08, 0, 2)]); part('jpbamboo', jpbamboo, 'jp,fence,run2', 1, .08, breaks=5)
part('jplantern', lambda m, l: (stonelamp(m, l, 0, 0, 1.0), setattr(m, 'lights', [(0, 1.05, .35, 9, 5, 2, 7, .15)])), 'jp,garden,lantern', .42, .42, [(0, 0, .28, .28, -.2, 1.6)], 8); part('jpsteps', jpsteps, 'jp,garden,path', .5, 2, []); part('jppond', jppond, 'jp,garden,pond', 2.05, 1.5, [(0, 0, 1.7, 1.1, -.2, .25)]); part('jpgravel', jpgravel, 'jp,garden,gravel', 2, 1.5, [(-.75, -.5, .55, .4, 0, .5)])
part('jpletter', lambda m, l: letter(m, l, TB, .92, ('WOOD', TB), ('KAWARA', T1)), 'jp,letter', .2, .25, breaks=5)

REND, CAPC = ('SIDING', REN, 6), ('CONCRETE', (.60, .57, .51))
def viwall(m, l): m.bx(-1, 1, -.6, .84, -.11, .11, *REND, 'ud'); m.bx(-1, 1, .84, .90, -.15, .15, *CAPC)
def vipillar(m, l): m.bx(-.21, .21, -.6, 1.22, -.21, .21, *REND, 'ud'); m.bx(-.25, .25, 1.22, 1.29, -.25, .25, *CAPC); f = F(m, 'f', .21); f.box(-.05, .05, .82, 1.04, 0, .07, 'METAL', FRAME); f.box(-.035, .035, .80, .82, .01, .06, 'EMISSIVE', GOLD, 40, 't'); m.lights = [(0, .72, .32, 8, 5, 2.4, 6, .08)]
def viscreen(m, l): # cedar slats on charcoal posts, seen from both sides
    [m.bx(x - .035, x + .035, -.5, 1.74, -.035, .035, 'METAL', FRAME, 0, 'd') for x in ((-.96, .0) if l == 0 else (-.96,))]; n, r = (14 if l == 0 else 8), random.Random(74); g = 1.62 / n
    for k in range(n): c = dye(CDR, r.uniform(.86, 1.12)); m.bx(-1, 1, .08 + k * g, .08 + k * g + g * .82, .036, .060, 'WOOD', c)
def lounger(m, x, z, l): # head towards -z
    [m.bx(x + s * .30 - .03, x + s * .30 + .03, .52, .60, z - .30, z + .95, 'WOOD', CDR) for s in (-1, 1)]; m.bx(x - .27, x + .27, .60, .70, z - .28, z + .95, *REND); a, b = V(x, .60, z - .28), V(x, 1.08, z - .86); n = V(0, .77, .64) * .10; q = lambda s, p: tuple(p + V(s * .27, 0, 0)); A0, B0, A1, B1 = a, b, a + n, b + n
    for F_ in ([(-1, A1), (1, A1), (1, B1), (-1, B1)], [(-1, B0), (1, B0), (1, A0), (-1, A0)], [(-1, B1), (1, B1), (1, B0), (-1, B0)], [(1, A1), (1, A0), (1, B0), (1, B1)], [(-1, A0), (-1, A1), (-1, B1), (-1, B0)]): m.poly([q(*e) for e in F_], *REND)
    [m.bx(x + s * .30 - .03, x + s * .30 + .03, .30, .52, z + w - .03, z + w + .03, 'WOOD', CDR, 0, 'ud') for s in (-1, 1) for w in ((-.24, .88) if l == 0 else ())]
def videck(m, l): # 5 x 3.4 m of cedar with two loungers, a side table and a plant
    r = random.Random(75); n = 24 if l == 0 else 1; w = 5 / n; [m.bx(-2.5 + k * w, -2.5 + (k + 1) * w - (.012 if l == 0 else 0), .18, .30, -1.7, 1.7, 'WOOD', dye(CDR, r.uniform(.88, 1.1)), 0, 'd') for k in range(n)]; m.bx(-2.42, 2.42, -.4, .18, -1.62, 1.62, 'WOOD', (.05, .04, .035), 0, 'ud'); m.bx(-.7, .7, -.4, .15, 1.7, 2.05, 'WOOD', CDR, 0, 'db')
    lounger(m, -1.0, -.05, l); lounger(m, .55, -.05, l); m.cyl((-.22, .30, -.1), (-.22, .62, -.1), .05, .05, 6, 'METAL', FRAME); m.cyl((-.22, .62, -.1), (-.22, .65, -.1), .24, .24, 14 if l == 0 else 7, 'WOOD', CDR); olive(m, 1.95, .30, -1.15, 1.1, 1)
def vipool(m, l): # 7 x 3.6 m, raised by a step: the water stands above the lawn, since the ground cannot be cut
    pa = ('STONE', PAVE, 2); X, Z, x, z = 3.5, 1.8, 3.1, 1.4; [m.bx(*q, *pa, 'd') for q in ((-X, X, -.4, .24, z, Z), (-X, X, -.4, .24, -Z, -z), (-X, -x, -.4, .24, -z, z), (x, X, -.4, .24, -z, z))]; m.w = 9; m.poly([(-x, .16, z), (x, .16, z), (x, .16, -z), (-x, .16, -z)], 'WATER', (.55, .95, 1)); m.w = 1
    for s in (-1, 1): m.tube([(2.86, .12, s * .24), (2.9, .72, s * .24), (3.08, .86, s * .24), (3.3, .74, s * .24), (3.34, .24, s * .24)], .020, 6 if l == 0 else 4, 'METAL', (.75, .75, .74))
    l == 0 and [m.box((q, .12, -1.394), (.10, .03, .008), 'EMISSIVE', (.45, .85, 1), 40) for q in (-1.8, 0, 1.8)]; m.lights = [(0, .55, -.6, 1.6, 4.2, 5.2, 7, .3)]
def vicarport(m, l): carport(m, -1.7, 1.7, -2.7, 2.7, 2.35, True, 'l'); l == 0 and [m.bx(x - .05, x + .05, 2.18, 2.35, -2.6, 2.6, 'WOOD', CDR, 0, 'u') for x in (-.6, .6)]; m.bx(-1.62, 1.62, -.4, .035, -2.6, 2.7, 'STONE', PAVE, 2, 'd'); m.bx(-.5, .5, 2.325, 2.345, -.04, .04, 'EMISSIVE', GOLD, 40, 'u'); m.lights = [(0, 2.2, 0, 11, 7, 3.6, 9, .2)]
def viletter(m, l): m.bx(-.16, .16, -.4, 1.10, -.09, .09, *REND, 'd'); m.bx(-.19, .19, 1.10, 1.15, -.12, .12, *CAPC); f = F(m, 'f', .09); f.box(-.12, .12, .72, 1.0, 0, .025, 'METAL', FRAME); l == 0 and (f.box(-.09, .09, .92, .945, .025, .034, 'METAL', (.45, .45, .44)), f.box(-.09, .09, .50, .62, 0, .015, 'WOOD', CDR))
part('viwall', viwall, 'vi,wall,run2', 1, .15); part('vipillar', vipillar, 'vi,pillar', .25, .25); part('viscreen', viscreen, 'vi,fence,run2', 1, .07, breaks=6); part('videck', videck, 'vi,garden,deck', 2.5, 1.7, [(0, 0, 2.5, 1.7, -.4, .3)]); part('vipool', vipool, 'vi,garden,pool', 3.5, 1.8, [(0, 0, 3.5, 1.8, -.4, .24)])
part('vicarport', vicarport, 'vi,carport', 1.72, 2.72, [(0, -2.6, 1.6, .06, 0, 2.4), (-1.6, -.9, .06, 1.7, 0, 2.4), (1.58, 2.58, .07, .07, 0, 2.4), (-1.58, 2.58, .07, .07, 0, 2.4), (1.58, -2.58, .07, .07, 0, 2.4)]); part('viletter', viletter, 'vi,letter', .19, .12, breaks=7)

RAIL = (.27, .225, .18)
def fafence(m, l): # posts at the left end and in the middle, so that pieces join up
    r = random.Random(76)
    for x in (-.95, .05): m.bx(x - .055, x + .055, -.6, 1.16, -.055, .055, 'WOOD', dye(RAIL, r.uniform(.85, 1.1)), 0, 'd')
    for y in (.34, .68, 1.0): m.bx(-1, 1, y - .055, y + .055, .056, .092, 'WOOD', dye(RAIL, r.uniform(.9, 1.15)), 0)
def fagate(m, l): # field gate of 3.4 m in the same fence, one leaf with a brace
    [m.bx(x - .09, x + .09, -.7, 1.42, -.09, .09, 'WOOD', RAIL, 0, 'd') for x in (-1.85, 1.85)]; [m.bx(-1.72, 1.72, y - .045, y + .045, -.02, .02, 'WOOD', RAIL) for y in (.22, .46, .70, .94, 1.20)]; [m.bx(x - .05, x + .05, .14, 1.28, .021, .055, 'WOOD', RAIL) for x in (-1.66, 0, 1.66)]; [m.bx(a, b, y - .055, y + .055, .056, .092, 'WOOD', RAIL) for a, b in ((-2, -1.941), (1.941, 2)) for y in (.34, .68, 1.0)]
    for s in (-1, 1): a, b = V(s * 1.6, .20, -.04), V(s * .06, 1.20, -.04); d = (b - a).normalized(); w = V(-d.y, d.x, 0) * .045; q = [a - w, b - w, b + w, a + w]; m.poly([tuple(p) for p in (q[::-1] if s < 0 else q)], 'WOOD', RAIL); m.poly([tuple(p + V(0, 0, .018)) for p in (q if s < 0 else q[::-1])], 'WOOD', RAIL)
    l == 0 and [m.box((-1.74, y, 0), (.05, .025, .03), 'METAL', IRON) for y in (.30, 1.12)]
def falogs(m, l): # log pile under its own small roof
    [m.bx(x - .05, x + .05, -.4, 1.62 if z < 0 else 1.78, z - .05, z + .05, 'WOOD', RAIL, 0, 'ud') for x in (-1.15, 1.15) for z in (-.36, .36)]; firewood(m, l, fr('f', -.31), -1.08, 1.08, .06, 1.30, 0, .60, 77, .15); m.bx(-1.08, 1.08, .06, 1.33, -.33, -.31, 'WOOD', (.10, .072, .05), 0, 'd') if l else [m.poly([(x + cos(a + 2 * pi * q / 5) * -k, y + sin(a + 2 * pi * q / 5) * k, -.34) for q in range(5)], 'WOOD', (.44 * g, .31 * g, .19 * g)) for r in (random.Random(78),) for j in range(8) for i in range(13) for x, y, k, a, g in ((-.98 + i * .16 + (j & 1) * .07, .15 + j * .155, r.uniform(.058, .076), r.uniform(0, 2), r.uniform(.7, 1.15)),)]
    f = lambda z, d: 1.70 + z * .22 + d; z0, z1 = -.62, .66; m.poly([(-1.35, f(z1, .07), z1), (1.35, f(z1, .07), z1), (1.35, f(z0, .07), z0), (-1.35, f(z0, .07), z0)], 'KAWARA', T1, 1, [(0, 0), (2.7, 0), (2.7, 1.3), (0, 1.3)]); m.poly([(-1.35, f(z0, 0), z0), (1.35, f(z0, 0), z0), (1.35, f(z1, 0), z1), (-1.35, f(z1, 0), z1)], 'WOOD', DK)
    [m.poly([(-1.35 * k, f(z, 0), z), (1.35 * k, f(z, 0), z), (1.35 * k, f(z, .07), z), (-1.35 * k, f(z, .07), z)], 'WOOD', DK) for z, k in ((z1, 1), (z0, -1))]; [m.poly([(x, f(z1, 0), z1), (x, f(z0, 0), z0), (x, f(z0, .07), z0), (x, f(z1, .07), z1)][::k], 'WOOD', DK) for x, k in ((1.35, 1), (-1.35, -1))]
def fabarrow(m, l): # wooden wheelbarrow, handles towards +z
    n = 14 if l == 0 else 8; m.cyl((-.035, .22, -.62), (.035, .22, -.62), .22, .22, n, 'RUBBER', WHITE, 1); m.cyl((-.045, .22, -.62), (.045, .22, -.62), .14, .14, n, 'METAL', (.30, .29, .27)); W_ = (.30, .22, .15)
    for s in (-1, 1): m.tube([(s * .10, .22, -.70), (s * .24, .40, .15), (s * .30, .58, .85)], .024, 6 if l == 0 else 4, 'WOOD', W_); m.bx(s * .27 - .02, s * .27 + .02, 0, .46, .26, .30, 'WOOD', W_)
    lo, hi = [(-.20, .40, .28), (.20, .40, .28), (.17, .34, -.34), (-.17, .34, -.34)], [(-.34, .68, .42), (.34, .68, .42), (.29, .70, -.52), (-.29, .70, -.52)]; m.poly(lo, 'WOOD', W_); m.poly([(x, y - .02, z) for x, y, z in lo][::-1], 'WOOD', W_)
    for k in range(4): j = (k + 1) % 4; m.poly([lo[k], lo[j], hi[j], hi[k]], 'WOOD', W_); m.poly([(hi[k][0] * .95, hi[k][1], hi[k][2] * .95), (hi[j][0] * .95, hi[j][1], hi[j][2] * .95), (lo[j][0] * .95, lo[j][1] + .01, lo[j][2] * .95), (lo[k][0] * .95, lo[k][1] + .01, lo[k][2] * .95)], 'WOOD', (.22, .16, .11))
def fabench(m, l): # garden bench of oak
    c = (.33, .245, .165); [m.bx(-.75, .75, .43, .47, z - .055, z + .055, 'WOOD', c) for z in (-.14, -.01, .12)]; [m.bx(-.75, .75, y, y + .10, -.27, -.235, 'WOOD', c) for y in (.60, .76)]
    for x in (-.62, .62): m.bx(x - .035, x + .035, -.1, .43, .08, .15, 'WOOD', c, 0, 'd'); m.bx(x - .035, x + .035, -.1, .88, -.315, -.27, 'WOOD', c, 0, 'd'); m.bx(x - .035, x + .035, .36, .43, -.27, .08, 'WOOD', c, 0, 'fb'); l == 0 and (m.bx(x - .035, x + .035, .62, .66, -.27, .17, 'WOOD', c), m.bx(x - .03, x + .03, .47, .62, .09, .14, 'WOOD', c, 0, 'ud'))
part('fafence', fafence, 'fa,fence,run2', 1, .09, breaks=9); part('fagate', fagate, 'fa,gate,run4', 2, .09, [(-1.85, 0, .1, .1, -.5, 1.4), (1.85, 0, .1, .1, -.5, 1.4), (0, 0, 1.75, .05, .1, 1.3)], breaks=10); part('falogs', falogs, 'fa,garden,logs', 1.35, .66, [(0, 0, 1.2, .4, -.2, 1.7)]); part('fabarrow', fabarrow, 'fa,garden,barrow', .35, .9, breaks=4)
part('fabench', fabench, 'fa,hs,garden,bench', .75, .32, [(0, -.05, .75, .25, 0, .8)], 6); part('faletter', lambda m, l: letter(m, l, FT2, .90, ('WOOD', FT2), ('KAWARA', T1)), 'fa,letter', .2, .25, breaks=5)

def hedge(m, l): # clipped, 1.25 m high; the leaves of one piece reach into the next
    c = (.25, .34, .18); S.hedge(m, -1, 1, -.32, .32, -.3, 1.25, c, 720, .20, 9); m.f = [f if k > 4 else (f[0], f[1], tuple(q * .84 for q in c)) + tuple(f[3:]) for k, f in enumerate(m.f)]
def table(m, l): # round garden table with four chairs
    n = 18 if l == 0 else 8; c = (.35, .26, .175); m.cyl((0, .70, 0), (0, .735, 0), .55, .55, n, 'WOOD', c); m.cyl((0, .03, 0), (0, .70, 0), .035, .035, 6, 'METAL', IRON); m.cyl((0, -.05, 0), (0, .03, 0), .26, .22, n, 'METAL', IRON)
    for k in range(4):
        q = G(l); q.bx(-.21, .21, .43, .46, -.20, .20, 'WOOD', c); q.bx(-.21, .21, .66, .86, -.225, -.20, 'WOOD', c); [q.bx(x - .013, x + .013, -.05, .86 if z < 0 else .43, z - .013, z + .013, 'METAL', IRON, 0, 'd') for x in (-.19, .19) for z in (-.185, .185)]; a = k * pi / 2 + .35 + (.12 if k == 2 else 0); d = .80 if k != 1 else .95; m.add(q, (-sin(a) * d, 0, -cos(a) * d), a)
def pole(m, l): # tarred wooden pole. Cables along z hang at the points of sbpole: power x -.9, 0, .9 at y 10.07 and 9.27, z .145 (upper middle z 0); telephone (0, 7.10, .16), (0, 6.70, .16)
    n = 12 if l == 0 else 7; c, a = (.20, .15, .11), (.27, .21, .16); m.w = 4; m.cyl((0, -.7, 0), (0, 9.88, 0), .165, .105, n, 'WOOD', c); m.w = 1; m.cyl((0, 9.88, 0), (0, 9.93, 0), .13, .04, n, 'GALV')
    for y in (9.82, 9.02): m.bx(-1.05, 1.05, y - .055, y + .055, .10, .19, 'WOOD', a); [S.insulator(m, x, y + .055, .185) for x in ((-.9, .9) if y > 9.5 else (-.9, 0, .9))]; l == 0 and [m.tube([(s * .62, y - .04, .145), (s * .06, y - .55, .13)], .017, 4, 'GALV') for s in (-1, 1)]
    S.insulator(m, 0, 9.90, .17, 0); [m.bx(-.13, .13, y - .04, y + .04, .09, .165, 'WOOD', a) for y in (7.1, 6.7)]
    m.tube([(0, 4.85, .13), (0, 5.15, .42), (0, 5.12, .80)], .02, 6 if l == 0 else 4, 'GALV'); m.cyl((0, 5.14, .80), (0, 4.98, .80), .05, .21, 12 if l == 0 else 6, 'METAL', (.10, .15, .13)); m.cyl((0, 5.01, .80), (0, 4.90, .80), .055, .035, 8 if l == 0 else 5, 'EMISSIVE', GOLD, 80); m.lights = [(0, 4.82, .80, 17, 10.5, 4.6, 13, .2)]
    if l == 0: [m.cyl((0, 2.6 + k * .45, 0), ((.28 if k & 1 else -.28), 2.6 + k * .45, 0), .012, .012, 5, 'GALV') for k in range(9)]; [m.cyl((0, y, 0), (0, y + .05, 0), .169 - y * .0057, .169 - y * .0057, 12, 'GALV') for y in (3.6, 6.3)]
part('hedge', hedge, 'hs,vi,fa,jp,hedge,run2', 1, .34); part('table', table, 'hs,vi,garden,table', 1.15, 1.15, breaks=5); part('pole', pole, 'jp,fa,pole', 1.05, 1.0, [(0, 0, .17, .17, -.6, 9.8)])


done()
if os.environ.get('BLEND'): blend(os.environ['BLEND'])
