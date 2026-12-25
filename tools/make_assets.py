# Builds every instanced model of the open world and writes assets/models.nsm.
# Run:  Blender -b --factory-startup --python tools/make_assets.py [-- --preview out.png]
# Axes are the engine's: x right, y up, +z the front of the object. Units are metres.
import bpy, bmesh, math, random, struct, sys, os; import numpy as np
from mathutils import Vector, Matrix
R = random.Random(7)
# must match enum Mat in src/shared.h
MAT = dict(CONCRETE=2, METAL=6, EMISSIVE=7, SIGN=8, BARK=9, LEAF=10, RUBBER=13, GALV=15, PLASTIC=20, TERRAIN=26, KAWARA=27, SIDING=28, HOUSEWIN=29, WOOD=30, ROCK=31, VPAINT=32, GLASS=33, LAMP=34, RIM=14, SCAN=36, ROAD=0, SIDEWALK=1, WATER=11, CARBODY=12, ROOF=18, SCREEN=19, OFFICE=3, APARTMENT=4, SHOP=5, CURTAIN=37, SNOW=38, SAND=39, STONE=40, THATCH=41, SHOJI=42, FALLS=43, RUST=44, BALLAST=45)
def V(*a): return Vector(a)
class M:
    """Polygon soup with per-face material, parameter, colour and optional uv."""
    def __init__(s): s.v = []; s.f = []; s.scans = []
    def poly(s, pts, mat, col=(1, 1, 1), par=0, uv=None, smooth=False):
        o = len(s.v); s.v += [Vector(p) for p in pts]; s.f.append((list(range(o, o + len(pts))), MAT[mat] | par << 8, col, uv, smooth))
    def mesh(s, vs, fs, mat, col=(1, 1, 1), par=0, smooth=True):
        o = len(s.v); s.v += [Vector(p) for p in vs]
        for f in fs: s.f.append(([o + i for i in f], MAT[mat] | par << 8, col, None, smooth))
    def box(s, c, h, mat, col=(1, 1, 1), par=0, rot=0, skip=''):
        cx, cy, cz = c; hx, hy, hz = h; cr, sr = math.cos(rot), math.sin(rot)
        P = [(x * hx, y * hy, z * hz) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]; P = [(cx + x * cr + z * sr, cy + y, cz - x * sr + z * cr) for x, y, z in P]
        F = {'l': (0, 1, 3, 2), 'r': (5, 4, 6, 7), 'd': (0, 4, 5, 1), 'u': (3, 7, 6, 2), 'b': (4, 0, 2, 6), 'f': (1, 5, 7, 3)}
        s.mesh(P, [F[k] for k in F if k not in skip], mat, col, par, False)
    def cyl(s, a, b, ra, rb, n, mat, col=(1, 1, 1), par=0, caps=True, smooth=True):
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.cross(V(0, 1, 0) if abs(d.y) < .9 else V(1, 0, 0)).normalized(); w = d.cross(u); vs = []
        for k in range(n): r = u * math.cos(2 * math.pi * k / n) + w * math.sin(2 * math.pi * k / n); vs += [a + r * ra, b + r * rb]
        s.mesh(vs, [(2 * k, 2 * ((k + 1) % n), 2 * ((k + 1) % n) + 1, 2 * k + 1) for k in range(n)], mat, col, par, smooth)
        if caps: s.mesh(vs, [[2 * k for k in range(n)][::-1], [2 * k + 1 for k in range(n)]], mat, col, par, False)
    def scan(s, raw, off=(0, 0, 0), rot=0, sc=1): s.scans.append((raw, off, rot, sc)) # a scanned part, added after this model's bevels
    def tube(s, pts, r, n, mat, col=(1, 1, 1), par=0):
        for a, b in zip(pts, pts[1:]): s.cyl(a, b, r, r, n, mat, col, par, False)
    def add(s, o, off=(0, 0, 0), rot=0, sc=1):
        k = len(s.v); c, q = math.cos(rot), math.sin(rot); s.v += [V((p.x * c + p.z * q) * sc + off[0], p.y * sc + off[1], (-p.x * q + p.z * c) * sc + off[2]) for p in o.v]; s.f += [([i + k for i in f[0]],) + f[1:] for f in o.f]
def octa(n): # same octahedral normal packing as packNormal() in src/geometry.cpp
    x, y, z = n; l = abs(x) + abs(y) + abs(z) + 1e-9; x, y, z = x / l, y / l, z / l
    if y < 0: x, z = (1 - abs(z)) * (1 if x >= 0 else -1), (1 - abs(x)) * (1 if z >= 0 else -1)
    return round(max(-1, min(1, x)) * 32767), round(max(-1, min(1, z)) * 32767)
OUT = []
def emit(name, m, bevel=0, seg=2, decimate=None, leaf=False, angle=35):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in m.v], [], [f[0] for f in m.f]); mats = sorted({(f[1], tuple(round(c, 4) for c in f[2])) for f in m.f}); ix = {k: i for i, k in enumerate(mats)}
    for i in range(len(mats)): me.materials.append(bpy.data.materials.new(str(i)))
    uv = me.uv_layers.new(name='uv')
    for p, f in zip(me.polygons, m.f):
        p.material_index = ix[(f[1], tuple(round(c, 4) for c in f[2]))]; p.use_smooth = f[4]; n = p.normal
        for j, li in enumerate(p.loop_indices):
            if f[3]: uv.data[li].uv = f[3][j]
            else:
                q = me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv = (q.x, q.z) if abs(n.y) > .7 else (q.x * (1 if n.z > 0 else -1), q.y) if abs(n.z) > abs(n.x) else (-q.z * (1 if n.x > 0 else -1), q.y)
    ob = bpy.data.objects.new(name, me); ob['leaf'] = leaf; bpy.context.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob
    if not leaf:
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0004); bm.to_mesh(me); bm.free()
    if bevel: b = ob.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(angle); b.use_clamp_overlap = True; b.harden_normals = True
    if decimate: d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = decimate
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); e = ev.to_mesh(); e.calc_loop_triangles(); uvd = e.uv_layers[0].data; vs, idx, seen = [], [], {}
    centre = sum((v.co for v in e.vertices), V(0, 0, 0)) / max(1, len(e.vertices))
    for t in e.loop_triangles:
        mt, col = mats[t.material_index]
        for li, vi in zip(t.loops, t.vertices):
            p = e.vertices[vi].co; n = e.corner_normals[li].vector
            if leaf and (mt & 255) == MAT['LEAF']: # foliage is lit as a soft volume, not as separate cards
                o = V(p.x, max(p.y - centre.y, -1) * .7 + .8, p.z); n = (o.normalized() * .75 + Vector(n) * .35).normalized()
            u = uvd[li].uv; key = (vi, mt, col, round(n.x, 3), round(n.y, 3), round(n.z, 3), round(u[0], 4), round(u[1], 4))
            if key not in seen: seen[key] = len(vs); vs.append((*p, *n, u[0], u[1], mt, *col))
            idx.append(seen[key])
    for (rv, ri), off, rot, sc in m.scans:
        k = len(vs); c, q = math.cos(rot), math.sin(rot); vs += [((v[0] * c + v[2] * q) * sc + off[0], v[1] * sc + off[1], (-v[0] * q + v[2] * c) * sc + off[2], v[3] * c + v[5] * q, v[4], -v[3] * q + v[5] * c, *v[6:]) for v in rv]; idx += [i + k for i in ri]
    ev.to_mesh_clear(); OUT.append((name, vs, idx, ob)); print(f'{name:14s} {len(idx)//3:6d} triangles')

# ------------------------------------------------------------ scans (scans/objects, all CC0)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); LOADED = {}
def scanned(folder, node, layer, tris, smooth=40, keep=None, move=None, bulb=None):
    """One object of a downloaded glTF as (vertices, indices) in the engine's axes, thinned out to about `tris` triangles. keep: which materials stay; move: changes a point; bulb: material that glows."""
    if folder not in LOADED:
        old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, 'scans', 'objects', folder, folder + '.gltf')); LOADED[folder] = {o.name.split('.')[0]: o for o in bpy.data.objects if o not in old and o.type == 'MESH'}
        for o in LOADED[folder].values(): o.hide_render = True
    src = LOADED[folder][node]; me = src.data.copy(); names = [x.name.split('.')[0] for x in me.materials]
    if 'custom_normal' in me.attributes: me.attributes.remove(me.attributes['custom_normal'])
    bm = bmesh.new(); bm.from_mesh(me)
    if keep: bmesh.ops.delete(bm, geom=[f for f in bm.faces if names[f.material_index] not in keep], context='FACES')
    if move: move(bm)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0001); bmesh.ops.triangulate(bm, faces=bm.faces); count = len(bm.faces); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new('scan', me); bpy.context.collection.objects.link(ob); ob.hide_render = True
    if tris < count: d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = tris / count
    e = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); e.shade_smooth(); smooth and e.set_sharp_from_angle(angle=math.radians(smooth)); e.calc_loop_triangles(); uv = e.uv_layers[0].data; vs, idx, seen = [], [], {}
    for t in e.loop_triangles:
        glow = names[t.material_index] == bulb; mt = MAT['EMISSIVE'] | 90 << 8 if glow else MAT['SCAN'] | layer << 8; col = (1, .62, .28) if glow else (1, 1, 1)
        for li, vi in zip(t.loops, t.vertices):
            p = e.vertices[vi].co; n = e.corner_normals[li].vector; u = uv[li].uv; w = (p.x, p.z, -p.y, n.x, n.z, -n.y, u.x, 1 - u.y, mt, *col); key = tuple(round(c, 4) for c in w)
            if key not in seen: seen[key] = len(vs); vs.append(w)
            idx.append(seen[key])
    return vs, idx
def alone(name, raw, sc=1, y=0): m = M(); m.scan(raw, (0, y, 0), 0, sc); m.poly([(0, 0, 0), (0, 0, 0), (0, 0, 0)], 'METAL'); emit(name, m, leaf=True)
def clump(bm): # the shrub is delivered as a row of cut twigs: plant them around one point
    left, groups = set(bm.verts), []
    while left:
        todo = [left.pop()]; g = []
        while todo:
            v = todo.pop(); g.append(v)
            for ed in v.link_edges:
                o = ed.other_vert(v)
                if o in left: left.remove(o); todo.append(o)
        groups.append((min(v.co.x for v in g), max(v.co.x for v in g), g))
    groups.sort(key=lambda g: g[0]); twigs = []
    for a, b, g in groups:
        if twigs and a < twigs[-1][1]: twigs[-1][1] = max(b, twigs[-1][1]); twigs[-1][2] += g
        else: twigs.append([a, b, list(g)])
    print('twigs', len(twigs))
    for k, (a, b, g) in enumerate(twigs):
        c = (a + b) / 2; t = k * 2.4; r = .07 * math.sqrt(k); lean = Matrix.Rotation(.10 * math.sqrt(k), 3, Vector((-math.sin(t), math.cos(t), 0))); spin = Matrix.Rotation(t, 3, 'Z')
        for v in g: q = lean @ (spin @ Vector((v.co.x - c, v.co.y, v.co.z))); v.co = q + Vector((r * math.cos(t), r * math.sin(t), 0))
def scans():
    for l, n in enumerate((2600, 420)): alone(f'barrier_{l}', scanned('concrete_road_barrier', 'concrete_road_barrier', 21, n))
    for l, n in enumerate((1500, 220)): alone(f'cabinet_{l}', scanned('utility_box_01', 'utility_box_01_box', 29, n))
    for l, n in enumerate((2600, 420)): alone(f'lamp_{l}', scanned('street_lamp_01', 'street_lamp_01', 28, n, keep=('street_lamp_01', 'street_lamp_01_bulb'), bulb='street_lamp_01_bulb'))
    for l, n in enumerate((900, 90)): m = M(); m.scan(scanned('water_manhole_cover', 'water_manhole_cover', 30, n)); m.scan(scanned('water_manhole_cover', 'water_manhole_cover_frame', 30, n // 3)); m.poly([(0, 0, 0)] * 3, 'METAL'); emit(f'manhole_{l}', m, leaf=True)
    for k, q in enumerate('abcd'):
        for l, n in enumerate((9999, 420)): alone(f'fern{k}_{l}', scanned('fern_02', 'fern_02_' + q, 23, n, 0, move=centre), 1.5)
    for l, n in enumerate((5200, 900)): alone(f'sprig0_{l}', scanned('shrub_01', 'shrub_01_a', 27, n, 0, move=clump), 1.9)
    for k in range(6):
        for l, n in enumerate((1100, 200)): raw = scanned('rock_moss_set_01', f'rock_moss_set_01_rock0{k + 1}', 26, n, 0, move=centre); r = max(math.hypot(v[0], v[2]) for v in raw[0]); alone(f'rock{k}_{l}', raw, 1 / r, -.12)
def centre(bm): # the parts of a set stand side by side
    P = [v.co for v in bm.verts]; c = Vector(((min(p.x for p in P) + max(p.x for p in P)) / 2, (min(p.y for p in P) + max(p.y for p in P)) / 2, min(p.z for p in P)))
    for v in bm.verts: v.co -= c

# ------------------------------------------------------------ plants
def cards(m, H, w, y0, kind, col, r): # far away a tree is three crossed cards with its silhouette cut out in the shader
    a0 = r.random() * 3
    for k in range(3): a = a0 + k * math.pi / 3; d = V(math.cos(a), 0, math.sin(a)) * w; g = r.uniform(.9, 1.1); m.poly([-d + V(0, y0, 0), d + V(0, y0, 0), d + V(0, H, 0), -d + V(0, H, 0)], 'LEAF', tuple(c * g for c in col), kind, [(-1, 0), (1, 0), (1, 1), (-1, 1)])
def spray(m, o, d, L, wd, droop, fold, col, seg=1): # a folded twig; the needles are cut out in the shader (leafCut)
    s = V(-d.z, 0, d.x).normalized(); P = lambda t: o + d * L * t + V(0, L * (droop * t - .18 * t * t), 0)
    for k in range(seg):
        t0, t1 = k / seg, (k + 1) / seg
        for sd in (-1, 1): e = s * sd * wd - V(0, wd * fold, 0); m.poly([P(t0), P(t1), P(t1) + e, P(t0) + e], 'LEAF', col, 1, [(0, t0), (0, t1), (sd, t1), (sd, t0)])
def cedar(lod, seed):
    r = random.Random(seed); m = M(); H = 17.5; bark = (.32, .20, .13); lean = V(r.uniform(-.25, .25), 0, r.uniform(-.25, .25))
    if lod == 2: cards(m, H, 2.75, .6, 4, (.215, .31, .175), r); return m
    ax = lambda y: lean * (y / H) ** 2; n = [7, 3][lod]
    for k in range(n): a, b = H * .97 * k / n - (.6 if k == 0 else 0), H * .97 * (k + 1) / n; q = lambda y: .33 * (1 - max(y, 0) / H) ** .9 + .025 + (.10 if y <= 0 else 0); m.cyl(ax(a) + V(0, a, 0), ax(b) + V(0, b, 0), q(a), q(b), [11, 6][lod], 'BARK', bark, caps=False)
    whorls, per = [(44, 6), (23, 5)][lod]
    for w in range(whorls):
        u = w / whorls; y = 2.6 + (H - 2.9) * u ** .94; full = (2.55 * (1 - u) ** .66 + .22) * min(1, .55 + u * 4) * r.uniform(.80, 1.14)
        for b in range(per):
            if r.random() < .07: continue
            a = w * 2.4 + b * 2 * math.pi / per + r.uniform(-.38, .38); L = full * r.uniform(.66, 1.16); d = V(math.cos(a), 0, math.sin(a)); s = V(-d.z, 0, d.x); o = ax(y) + V(0, y + r.uniform(-.15, .15), 0); lift = r.uniform(.05, .42) * u; droop = -.10 - .34 * (1 - u) + lift; c = r.uniform(.66, 1.12) * (.66 + .42 * u); col = (.225 * c, .335 * c, .175 * c * r.uniform(.8, 1.12)); P = lambda t: o + d * L * t + V(0, L * (droop * t - .18 * t * t), 0)
            if lod == 0:
                m.cyl(o, P(.8), .024, .007, 3, 'BARK', bark, caps=False); spray(m, P(.42), d, L * .62, L * .17 + .08, droop - .25, r.uniform(.25, .7), col, 2); k = 5
                for j in range(k): t = .20 + .62 * j / (k - 1); sd = 1 if j & 1 else -1; e = (d * .62 + s * sd * r.uniform(.62, .95)).normalized(); l = L * (.52 - .34 * t) + .16; g = r.uniform(.86, 1.12); spray(m, P(t), e, l, l * .32 + .05, droop * .6 - r.uniform(.05, .3), r.uniform(.2, .8), tuple(x * g for x in col))
            else:
                spray(m, P(.25), d, L * .80, L * .30 + .12, droop - .12, r.uniform(.25, .6), col)
                for sd in (-1, 1): l = L * .50 + .15; spray(m, P(.22), (d * .6 + s * sd * .8).normalized(), l, l * .36 + .06, droop * .7 - .15, .4, col)
    return m
def pine(lod, seed): # Japanese red pine: bare leaning trunk, flat pads of needles
    r = random.Random(seed); m = M(); H = 12.5; bark = (.52, .27, .17)
    if lod == 2: cards(m, H + .6, 3.7, .4, 6, (.215, .30, .15), r); return m
    pts = [V(0, -.4, 0)]; d = V(r.uniform(-.25, .25), 1, r.uniform(-.25, .25)); n = 8
    for k in range(n): d = (d + V(r.uniform(-.24, .24), .25, r.uniform(-.24, .24))).normalized(); pts.append(pts[-1] + d * H / n)
    for k in range(n): m.cyl(pts[k], pts[k + 1], .24 * (1.12 - k / n), .24 * (1.12 - (k + 1) / n), [9, 5][lod], 'BARK', bark, caps=False)
    pads = []
    for k in range(15):
        u = .42 + .58 * k / 14; i = min(int(u * n), n - 1); o = pts[i].lerp(pts[i + 1], u * n - i); a = k * 2.4 + r.uniform(-.5, .5); L = (3.1 * (1 - u) ** .55 + .5) * r.uniform(.7, 1.15); q = o + V(math.cos(a) * L, L * r.uniform(.10, .38), math.sin(a) * L); mid = o.lerp(q, .5) - V(0, L * .07, 0); m.cyl(o, mid, .065, .045, [5, 3][lod], 'BARK', bark, caps=False); m.cyl(mid, q, .045, .02, [5, 3][lod], 'BARK', bark, caps=False); pads.append((q, .85 + L * .24)); pads.append((mid + V(0, .15, 0), .5 + L * .12))
    for q, rad in pads:
        for k in range([26, 9][lod]): a = r.uniform(0, 6.283); t = math.sqrt(r.random()); o = q + V(math.cos(a) * rad * t * .75, r.uniform(-.10, .22) * rad * (1.3 - t), math.sin(a) * rad * t * .75); f = a + r.uniform(-.7, .7); l = [.50, .85][lod] * r.uniform(.75, 1.25); c = r.uniform(.68, 1.12) * (.8 + .3 * (o.y - q.y) / rad); spray(m, o, V(math.cos(f), r.uniform(.05, .7), math.sin(f)).normalized(), l, l * [.42, .5][lod], 0, r.uniform(-.5, .4), (.22 * c, .315 * c, .145 * c))
    return m
def broad(lod, seed, H=8.5, spread=1.0, clump=1.0):
    r = random.Random(seed); m = M(); tips = []; bark = (.36, .28, .22)
    def grow(p, d, L, rad, depth):
        q = p + d * L; m.cyl(p, q, rad, rad * .68, [8, 5, 3][lod] if depth == 0 else [5, 3, 3][lod], 'BARK', bark, 2 if seed == 5 else 1, caps=False)
        if depth >= [3, 2, 1][lod]: tips.append((q, L)); return
        k = 3 if depth else 4
        for i in range(k):
            a = i * 2 * math.pi / k + r.uniform(-.5, .5) + depth; t = r.uniform(.45, .85); nd = (d * (.75 if depth else .95) + V(math.cos(a) * spread, r.uniform(.0, .35), math.sin(a) * spread) * t).normalized(); grow(q - d * L * r.uniform(0, .25), nd, L * r.uniform(.62, .80), rad * .58, depth + 1)
        if depth: tips.append((q, L * .8))
    grow(V(0, -.4, 0), V(r.uniform(-.06, .06), 1, r.uniform(-.06, .06)).normalized(), H * .34, H * .022, 0)
    if lod == 2: m = M(); cards(m, max(q.y + L * .8 for q, L in tips), max(math.hypot(q.x, q.z) + L * .8 for q, L in tips), H * .04, 5, (.82, .82, .82), r); return m
    total = [1500, 430][lod]; size = [.27, .46][lod]
    for k in range(total):
        q, L = tips[k % len(tips)]; o = V(r.gauss(0, 1), r.gauss(0, .72), r.gauss(0, 1)); o = o.normalized() * r.random() ** .42; p = q + o * L * .95 * clump; a = V(r.uniform(-1, 1), r.uniform(-.5, .5), r.uniform(-1, 1)).normalized(); b = a.cross(V(r.uniform(-1, 1), 1, r.uniform(-1, 1))).normalized(); s = size * r.uniform(.7, 1.3); g = (.62 + .38 * (o.y * .5 + .5)) * r.uniform(.70, 1.15)
        n = [5, 5][lod]; c = k * 5; m.poly([p - a * s - b * s, p + a * s - b * s, p + a * s + b * s, p - a * s + b * s], 'LEAF', (g, g * r.uniform(.9, 1.05), g * .95), 2, [(c, 0), (c + n, 0), (c + n, n), (c, n)])
    return m
def bush(lod, seed):
    r = random.Random(seed); m = M()
    for k in range([420, 95][lod]):
        o = V(r.gauss(0, 1), abs(r.gauss(0, 1)), r.gauss(0, 1)).normalized() * r.uniform(.55, 1); p = V(o.x * .95, o.y * .8 + .05, o.z * .95); a = V(r.uniform(-1, 1), r.uniform(-.4, .6), r.uniform(-1, 1)).normalized(); b = a.cross(V(r.uniform(-1, 1), 1, r.uniform(-1, 1))).normalized(); s = [.125, .24][lod] * r.uniform(.7, 1.3); g = r.uniform(.6, 1.05) * (.6 + .4 * o.y); c = k * 3; m.poly([p - a * s - b * s, p + a * s - b * s, p + a * s + b * s, p - a * s + b * s], 'LEAF', (.42 * g, .55 * g, .24 * g), 3, [(c, 0), (c + 3, 0), (c + 3, 3), (c, 3)])
    return m
def grass(seed, n, h):
    r = random.Random(seed); m = M()
    for k in range(n):
        a = r.uniform(0, 6.28); d = math.sqrt(r.random()) * .75; p = V(math.cos(a) * d, -.04, math.sin(a) * d); f = r.uniform(0, 6.28); w = V(math.cos(f), 0, math.sin(f)) * .013 * r.uniform(.8, 1.5); L = h * r.uniform(.5, 1.15); ln = V(math.cos(f + 1.3), 0, math.sin(f + 1.3)) * L * r.uniform(.15, .55); g = r.uniform(.6, 1.1); dry = r.random() < .3; col = (.62 * g, .55 * g, .28 * g) if dry else (.36 * g, .50 * g, .20 * g); mid = p + V(0, L * .6, 0) + ln * .35; m.poly([p - w, p + w, mid + w * .8, mid - w * .8], 'LEAF', col); m.poly([mid - w * .8, mid + w * .8, p + V(0, L * .92, 0) + ln], 'LEAF', col)
    return m
def bamboo(lod, seed):
    r = random.Random(seed); m = M()
    for s in range(7):
        a = r.uniform(0, 6.28); d = r.uniform(0, 1.3); x, z = math.cos(a) * d, math.sin(a) * d; H = r.uniform(8, 12); lx, lz = r.uniform(-1.4, 1.4), r.uniform(-1.4, 1.4); P = lambda t: V(x + lx * t * t, H * t - .3, z + lz * t * t); n = [9, 4][lod]
        for k in range(n): m.cyl(P(k / n), P((k + 1) / n), .045 * (1.15 - k / n), .045 * (1.1 - (k + 1) / n), [6, 3][lod], 'LEAF', (.45, .62, .26), caps=False)
        for k in range([330, 60][lod]):
            t = r.uniform(.42, 1); p = P(t) + V(r.gauss(0, .42), r.gauss(0, .3), r.gauss(0, .42)); f = r.uniform(0, 6.28); q = V(math.cos(f), -.55, math.sin(f)) * [.26, .55][lod]; w = V(-math.sin(f), 0, math.cos(f)) * [.035, .11][lod]; g = r.uniform(.65, 1.1); m.poly([p, p + q * .5 + w, p + q, p + q * .5 - w], 'LEAF', (.40 * g, .58 * g, .22 * g))
    return m
# ------------------------------------------------------------ houses
DETAIL = False # closest detail level: shutters, railings, roof tile ends, everyday things
def window(m, x, y, z, w, h, ax, s, frame=(.12, .11, .10), seed=0, sill=True):
    """Aluminium window on a wall. ax 'z': the wall faces +-z (sign s); ax 'x': +-x."""
    def P(a, b, d): return (x + a * s, y + b, z + d * s) if ax == 'z' else (x + d * s, y + b, z - a * s)
    def bx(a0, a1, b0, b1, d0, d1, mat, col):
        q = [P(a, b, d) for a in (a0, a1) for b in (b0, b1) for d in (d0, d1)]; m.mesh(q, [(1, 5, 7, 3), (0, 1, 3, 2), (5, 4, 6, 7), (3, 7, 6, 2), (0, 4, 5, 1)], mat, col, 0, False)
    t = .05; bx(-w / 2 - t, -w / 2, -h / 2 - t, h / 2 + t, 0, .07, 'METAL', frame); bx(w / 2, w / 2 + t, -h / 2 - t, h / 2 + t, 0, .07, 'METAL', frame); bx(-w / 2, w / 2, h / 2, h / 2 + t, 0, .07, 'METAL', frame); bx(-w / 2 - .08, w / 2 + .08, -h / 2 - t * 1.4, -h / 2, 0, .12 if sill else .07, 'METAL', frame)
    if w > .8: bx(-.022, .022, -h / 2, h / 2, .01, .045, 'METAL', frame)
    if DETAIL:
        if w > 1.5: bx(-w / 2 - .12, w / 2 + .12, h / 2 + t, h / 2 + t + .24, 0, .17, 'METAL', (.70, .69, .66)); [bx(sg * (w / 2 + .075) - .025, sg * (w / 2 + .075) + .025, -h / 2, h / 2 + t, 0, .09, 'METAL', (.62, .61, .58)) for sg in (-1, 1)] # rolling shutter box and rails
        else: bx(-w / 2 - .14, w / 2 + .14, h / 2 + t + .06, h / 2 + t + .085, 0, .24, 'METAL', frame) # drip hood
        if y > 3.6 and h < 1.6: # railing in front of upstairs windows
            for b in (-h / 2 + .10, -h / 2 + .55): bx(-w / 2 - .06, w / 2 + .06, b, b + .03, .16, .185, 'METAL', frame)
            n = max(2, int(w / .13))
            for k in range(n + 1): a = -w / 2 - .05 + (w + .1) * k / n; bx(a - .008, a + .008, -h / 2 + .10, -h / 2 + .56, .165, .18, 'METAL', frame)
            for a in (-w / 2 - .05, w / 2 + .05): bx(a - .012, a + .012, -h / 2 + .3, -h / 2 + .33, 0, .17, 'METAL', frame)
    m.poly([P(-w / 2, -h / 2, .012), P(w / 2, -h / 2, .012), P(w / 2, h / 2, .012), P(-w / 2, h / 2, .012)], 'HOUSEWIN', (1, 1, 1), int(seed) & 63 | int(w * 10) << 6 | int(h * 10) << 12, [(0, 0), (w, 0), (w, h), (0, h)])
def roof(m, x0, x1, z0, z1, y, rise, over, kind, col, hip=False, lod=0):
    """Gable along x, or hip; tiles use uv in metres: u along the eave, v up the slope."""
    X0, X1, Z0, Z1 = x0 - over, x1 + over, z0 - over, z1 + over; zc = (Z0 + Z1) / 2; run = (Z1 - Z0) / 2; ye = y - over * rise / (run - over) if run > over else y; yt = ye + rise * run / (run - over); th = .11; sl = math.hypot(run, yt - ye); hx = min(run * .95, (X1 - X0) / 2 - .3) if hip else 0
    def face(pts, uv): m.poly(pts, 'KAWARA' if kind == 'tile' else 'METAL', col, 1 if kind == 'tile' else 0, uv)
    face([(X0, ye, Z1), (X1, ye, Z1), (X1 - hx, yt, zc), (X0 + hx, yt, zc)], [(X0, 0), (X1, 0), (X1 - hx, sl), (X0 + hx, sl)]); face([(X1, ye, Z0), (X0, ye, Z0), (X0 + hx, yt, zc), (X1 - hx, yt, zc)], [(-X1, 0), (-X0, 0), (-X0 - hx, sl), (-X1 + hx, sl)])
    sf = (.80, .78, .74); eave = [(X0, ye - th, Z0), (X1, ye - th, Z0), (X1, ye - th, Z1), (X0, ye - th, Z1)]
    if hip:
        s2 = math.hypot(hx, yt - ye); face([(X1, ye, Z1), (X1, ye, Z0), (X1 - hx, yt, zc)], [(-Z1, 0), (-Z0, 0), (-zc, s2)]); face([(X0, ye, Z0), (X0, ye, Z1), (X0 + hx, yt, zc)], [(Z0, 0), (Z1, 0), (zc, s2)]); m.poly(eave, 'CONCRETE', sf)
    else:
        for X, s in ((X0, -1), (X1, 1)): # barge boards and gable infill
            q = [(X, ye, Z0), (X, yt, zc), (X, ye, Z1), (X, ye - th * 1.6, Z1), (X, yt - th * 1.6, zc), (X, ye - th * 1.6, Z0)]; m.poly([q[0], q[1], q[4], q[5]] if s > 0 else [q[5], q[4], q[1], q[0]], 'WOOD', (.22, .16, .12)); m.poly([q[1], q[2], q[3], q[4]] if s > 0 else [q[4], q[3], q[2], q[1]], 'WOOD', (.22, .16, .12))
        for a, b in ((Z1, 1), (Z0, -1)): m.poly([(X0, ye - th, a), (X0, yt - th, zc), (X1, yt - th, zc), (X1, ye - th, a)][::b], 'CONCRETE', sf)
    for Z in (Z0, Z1): m.box(((X0 + X1) / 2, ye - th / 2, Z), ((X1 - X0) / 2, th / 2, .02), 'WOOD', (.22, .16, .12))
    if lod == 0:
        for Z, s in ((Z0, -1), (Z1, 1)): m.cyl((X0, ye - .06, Z + s * .07), (X1, ye - .08, Z + s * .07), .06, .06, 6, 'PLASTIC' if 0 else 'METAL', (.55, .53, .50))
        rc = tuple(c * .8 for c in col); m.cyl((X0 + hx - .05, yt + .03, zc), (X1 - hx + .05, yt + .03, zc), .13, .13, 8, 'KAWARA' if kind == 'tile' else 'METAL', rc)
        if kind == 'tile' and DETAIL: # round tile ends along the eaves, ridge courses and barge tiles
            n = int((X1 - X0) / .27)
            for k in range(n):
                x = X0 + (k + .5) * (X1 - X0) / n; sg = rise / (run - over)
                for Z, q in ((Z1, 1), (Z0, -1)): m.cyl((x, ye + .015, Z + q * .035), (x, ye + .015 + sg * .30, Z - q * .27), .062, .058, 7, 'KAWARA', col)
            for w, y in ((.17, .02), (.13, .09)): m.box(((X0 + X1) / 2, yt + y, zc), ((X1 - X0) / 2 - hx + .02, .035, w), 'KAWARA', rc)
            if not hip:
                for X in (X0 + .07, X1 - .07):
                    for q in (-1, 1): m.cyl((X, ye + .04, zc + q * run), (X, yt + .04, zc), .075, .075, 7, 'KAWARA', rc)
        if kind == 'metal' and DETAIL: # standing seams
            for k in range(int((X1 - X0) / .42) + 1):
                x = X0 + .02 + k * .42
                for q in (-1, 1): m.cyl((x, ye + .02, zc + q * run), (x, yt + .02, zc), .018, .018, 4, 'METAL', rc)
        if kind == 'tile':
            for X in (X0 + hx - .06, X1 - hx + .06): m.box((X, yt + .10, zc), (.05, .20, .17), 'KAWARA', rc)
            if hip:
                for X, tx in ((X0, X0 + hx), (X1, X1 - hx)):
                    for Z in (Z0, Z1): m.cyl((X, ye + .03, Z), (tx, yt + .03, zc), .09, .09, 6, 'KAWARA', rc)
    if not hip:
        return yt
    return yt
def walls(m, x0, x1, z0, z1, y0, y1, kind=0, col=(1, 1, 1), mat='SIDING'):
    for q in ([(x0, z1), (x1, z1)], [(x1, z1), (x1, z0)], [(x1, z0), (x0, z0)], [(x0, z0), (x0, z1)]):
        (a, b), (c, d) = q; L = math.hypot(c - a, d - b); m.poly([(a, y0, b), (c, y0, d), (c, y1, d), (a, y1, b)], mat, col, kind, [(0, y0), (L, y0), (L, y1), (0, y1)])
def gable(m, x0, x1, z0, z1, y, rise, kind, col, mat='SIDING'):
    zc = (z0 + z1) / 2
    for x, s in ((x0, -1), (x1, 1)): p = [(x, y, z1), (x, y, z0), (x, y + rise, zc)]; m.poly(p if s > 0 else [p[1], p[0], p[2]], mat, col, kind, [(0, y), (z1 - z0, y), ((z1 - z0) / 2, y + rise)] )
def aircon(m, x, y, z, rot=0):
    if DETAIL:
        if 'aircon' not in LOADED:
            LOADED['aircon'] = scanned('exterior_aircon_unit', 'exterior_aircon_unit', 22, 1500, keep=('exterior_aircon_unit_01',), move=lambda bm: bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -.09], context='VERTS')); print('aircon front', max(v[2] for v in LOADED['aircon'][0]))
        m.scan(LOADED['aircon'], (x, y + .07, z), rot); q = M()
        for k in range(17): h = .135 + k * .0275; q.box((-.06, h + .07, .105), (.29, .0022, .0022), 'METAL', (.62, .56, .42), skip='lr') # the wire guard in front of the fan
        m.add(q, (x, y, z), rot); return
    q = M(); q.box((0, .30, 0), (.40, .28, .15), 'METAL', (.78, .78, .74)); q.cyl((-.10, .30, .15), (-.10, .30, .165), .22, .22, 14, 'METAL', (.10, .10, .10)); q.box((0, .02, 0), (.38, .03, .13), 'CONCRETE', (.5, .5, .5)); m.add(q, (x, y, z), rot)
def door(m, x, y, z):
    m.box((x, y + 1.08, z + .02), (.52, 1.08, .05), 'METAL', (.16, .10, .07)); m.box((x, y + 1.05, z + .075), (.42, .98, .015), 'WOOD', (.30, .17, .10)); m.box((x + .33, y + 1.05, z + .11), (.015, .22, .02), 'METAL', (.7, .7, .7)); m.box((x + .8, y + 1.9, z + .06), (.07, .11, .05), 'EMISSIVE', (1, .78, .48), 60)
def house(kind, lod):
    m = M(); s = kind * 11; W = [(9.2, 7.6), (8.2, 8.4), (10.6, 7.2), (7.4, 8.8), (9.8, 8.0)][kind]; x0, x1, z0, z1 = -W[0] / 2, W[0] / 2, -W[1], 0; fr = [(.10, .09, .085), (.62, .61, .58), (.16, .12, .09), (.08, .08, .08), (.14, .11, .09)][kind]; f1, f2 = .45, 3.15; top = 5.85
    m.box(((x0 + x1) / 2, .14, (z0 + z1) / 2), (W[0] / 2 + .02, .33, W[1] / 2 + .02), 'CONCRETE', (.46, .46, .45)); W2 = lambda *a, **k: window(m, *a, frame=fr, **k) if lod == 0 else window_flat(m, *a, **k)
    if kind == 0: # two-storey suburban house, hip roof in grey tile
        walls(m, x0, x1, z0, z1, f1, top, 0); roof(m, x0, x1, z0, z1, top, 2.0, .62, 'tile', (.20, .21, .23), True, lod); roof(m, x0 + .2, x0 + 4.6, z1 - .05, z1 + 1.5, 2.95, .55, .25, 'tile', (.20, .21, .23), True, lod)
        for x, w in ((-2.6, 1.7), (1.0, .8), (2.9, 1.7)): W2(x, 4.55, z1, w, 1.15, 'z', 1, seed=s + int(x * 3))
        W2(2.4, 1.65, z1, 2.4, 1.95, 'z', 1, seed=s + 9); dx = -2.4
    elif kind == 1: # modern cube with a dark timber volume and flat roof
        walls(m, x0, x1, z0, z1, f1, 6.1, 1); m.box((0, 6.16, -W[1] / 2), (W[0] / 2 + .06, .09, W[1] / 2 + .06), 'METAL', (.12, .12, .13)); walls(m, -.4, x1 + .05, z1 - .1, z1 + .75, 3.1, 6.0, 2, (.36, .26, .19)); m.poly([(-.4, 6.0, .75), (x1 + .05, 6.0, .75), (x1 + .05, 6.0, -.1), (-.4, 6.0, -.1)], 'METAL', (.12, .12, .13)); m.poly([(-.4, 3.1, -.1), (x1 + .05, 3.1, -.1), (x1 + .05, 3.1, .75), (-.4, 3.1, .75)], 'WOOD', (.4, .28, .2))
        W2(1.9, 4.6, .75, 2.2, 1.5, 'z', 1, seed=s); W2(-2.3, 4.7, z1, .55, 1.6, 'z', 1, seed=s + 1); W2(2.2, 1.6, z1, 2.6, 2.0, 'z', 1, seed=s + 2); dx = -1.9
    elif kind == 2: # traditional house: single storey, deep eaves, timber and plaster
        top = 3.2; walls(m, x0, x1, z0, z1, f1, top, 3); roof(m, x0, x1, z0, z1, top, 2.35, .95, 'tile', (.17, .18, .20), False, lod); gable(m, x0, x1, z0, z1, top, 2.35, 3, (1, 1, 1))
        for x in (-4.2, -2.1, 0, 2.1, 4.2): m.box((x, 1.8, z1 + .02), (.07, 1.4, .05), 'WOOD', (.20, .13, .09))
        m.box((1.0, .42, .62), (4.1, .05, .55), 'WOOD', (.42, .29, .19)); W2(1.05, 1.62, z1, 1.95, 1.95, 'z', 1, seed=s); W2(3.15, 1.62, z1, 1.95, 1.95, 'z', 1, seed=s + 1); W2(-1.05, 1.62, z1, 1.95, 1.95, 'z', 1, seed=s + 2)
        for x in (-3, 5): m.cyl((x, 0, .95 + .2), (x, 2.75, 1.15), .07, .07, 8, 'WOOD', (.22, .14, .10))
        dx = -3.2
    elif kind == 3: # narrow three-storey town house with a carport
        top = 8.2; walls(m, x0, x1, z0, z1, 2.75, top, 0); walls(m, x0, x1, z0, z1 - 4.4, f1, 2.75, 5, (.7, .7, .7)); m.poly([(x0, 2.75, z0), (x1, 2.75, z0), (x1, 2.75, z1), (x0, 2.75, z1)], 'CONCRETE', (.6, .6, .58)); roof(m, x0, x1, z0, z1, top, 1.25, .28, 'metal', (.16, .15, .15), False, lod); gable(m, x0, x1, z0, z1, top, 1.25, 0, (1, 1, 1))
        for x in (x0 + .16, x1 - .16): m.box((x, 1.4, z1 - .16), (.14, 1.4, .14), 'CONCRETE', (.62, .62, .60))
        W2(-1.5, 4.3, z1, 1.7, 1.9, 'z', 1, seed=s); W2(1.9, 4.6, z1, .8, 1.2, 'z', 1, seed=s + 1); W2(-1.5, 7.0, z1, 1.7, 1.2, 'z', 1, seed=s + 2); W2(1.7, 7.0, z1, 1.2, 1.2, 'z', 1, seed=s + 3); dx = None
    else: # large gabled house with a first-floor balcony
        walls(m, x0, x1, z0, z1, f1, top, 0); walls(m, x0 - .01, x1 + .01, z0 - .01, z1 + .01, f1, 3.0, 5, (.95, .80, .68)); roof(m, x0, x1, z0, z1, top, 2.2, .55, 'tile', (.33, .15, .10), False, lod); gable(m, x0, x1, z0, z1, top, 2.2, 0, (1, 1, 1)); W2(-2.8, 4.35, z1, 1.8, 1.9, 'z', 1, seed=s); W2(.3, 4.35, z1, 1.8, 1.9, 'z', 1, seed=s + 1); W2(3.5, 4.6, z1, 1.2, 1.1, 'z', 1, seed=s + 2); W2(1.6, 1.75, z1, 2.5, 1.9, 'z', 1, seed=s + 3); W2(3.9, 1.9, z1, .8, 1.3, 'z', 1, seed=s + 4); dx = -2.2
    if kind in (0, 4): # balcony
        b0, b1 = (.9, 4.2) if kind == 0 else (-4.2, 1.6); m.box(((b0 + b1) / 2, 3.2, .60), ((b1 - b0) / 2, .09, .60), 'CONCRETE', (.62, .62, .60)); m.box(((b0 + b1) / 2, 3.72, 1.17), ((b1 - b0) / 2, .45, .03), 'SIDING', (.9, .9, .88), 1); m.box(((b0 + b1) / 2, 4.22, 1.17), ((b1 - b0) / 2 + .03, .025, .045), 'GALV')
        for b in (b0, b1): m.box((b, 3.72, .60), (.03, .45, .58), 'SIDING', (.9, .9, .88), 1); m.box((b, 1.62, 1.12), (.05, 1.5, .05), 'METAL', (.5, .5, .48)) 
    for sd, X in ((1, x1), (-1, x0)):
        ys = (1.75, 4.55) if top > 5 else (1.75,)
        for y in ys + ((7.0,) if kind == 3 else ()):
            for z in (-W[1] * .3, -W[1] * .72):
                if kind == 3 and y < 2.7 and z > -4.5: continue
                W2(X, y, z, [1.2, .75][int(z * 7 + y) & 1], 1.05, 'x', sd, seed=s + int(y * 5 + z * 3 + sd * 7) + 90)
    for x in (-W[0] * .25, W[0] * .25): W2(x, 1.75, z0, 1.2, 1.0, 'z', -1, seed=s + 40 + int(x)); W2(x, 4.55, z0, 1.2, 1.0, 'z', -1, seed=s + 50 + int(x)) if top > 5 else None
    if dx is not None:
        door(m, dx, f1, z1); m.box((dx, .16, z1 + .55), (.85, .16, .55), 'CONCRETE', (.55, .54, .52)); m.box((dx, .36, z1 + .35), (.75, .07, .35), 'CONCRETE', (.55, .54, .52))
        if kind != 0: m.box((dx, 2.85, z1 + .5), (.95, .05, .55), 'METAL', (.13, .13, .13))
    if lod == 0:
        aircon(m, x1 + .22, 0, -W[1] * .5, math.pi / 2); aircon(m, x0 - .22, 0, -W[1] * .55, -math.pi / 2); m.cyl((x1 - .12, .2, z1 + .06), (x1 - .12, top - .1, z1 + .06), .035, .035, 6, 'METAL', (.6, .58, .55)); m.cyl((x0 + .12, .2, z0 - .06), (x0 + .12, top - .1, z0 - .06), .035, .035, 6, 'METAL', (.6, .58, .55)); m.box((x0 - .06, 1.5, -1.0), (.05, .22, .14), 'METAL', (.75, .75, .72)); m.box((x1 + .25, .6, -W[1] * .5 - 1.3), (.18, .6, .28), 'METAL', (.72, .72, .70))
        m.cyl((x1 - 1.2, top + 1.2, -W[1] * .7), (x1 - 1.2, top + 3.4, -W[1] * .7), .02, .02, 5, 'GALV')
        for k in range(6): m.box((x1 - 1.2, top + 3.2, -W[1] * .7 - .5 + k * .2), (.32 - .03 * k, .008, .008), 'GALV')
        if DETAIL: things(m, kind, x0, x1, z0, z1, top, dx)
    return m
def pot(m, x, z, s, r): # plant pot by the door
    m.cyl((x, .30, z), (x, .30 + .26 * s, z), .11 * s, .15 * s, 10, 'WOOD', r.choice([(.55, .27, .17), (.62, .60, .56), (.20, .21, .24)]))
    for k in range(26): a = r.uniform(0, 6.283); l = s * r.uniform(.16, .36); g = r.uniform(.7, 1.1); p = V(x, .30 + .25 * s, z); q = p + V(math.cos(a) * l * .7, l, math.sin(a) * l * .7); w = V(-math.sin(a), 0, math.cos(a)) * .035 * s; m.poly([p, p.lerp(q, .5) + w, q, p.lerp(q, .5) - w], 'LEAF', (.40 * g, .58 * g, .26 * g))
def bicycle(m, x, z, rot, col): # city bike with a basket
    b = M(); T = lambda pts, rr, c, mat='METAL': b.tube([V(*p) for p in pts], rr, 6, mat, c); dark = (.05, .05, .05)
    for zz in (-.52, .52): b.tube([V(0, .33 + math.sin(k * .3927) * .32, zz + math.cos(k * .3927) * .32) for k in range(17)], .018, 5, 'RUBBER', (1, 1, 1), 1); b.cyl((-.04, .33, zz), (.04, .33, zz), .03, .03, 8, 'GALV'); [b.cyl((0, .33, zz), (0, .33 + math.sin(k * .785) * .31, zz + math.cos(k * .785) * .31), .004, .004, 3, 'GALV') for k in range(8)]; T([(0, .33 + math.sin(k * .3) * .36, zz + math.cos(k * .3) * .36) for k in range(1, 9)], .022, col)
    T([(0, .33, -.52), (0, .30, -.08), (0, .42, .30), (0, .80, .40)], .02, col); T([(0, .30, -.08), (0, .82, -.22)], .018, col); T([(0, .33, .52), (0, .98, .36)], .016, col); T([(-.26, 1.0, .18), (-.2, 1.02, .34), (.2, 1.02, .34), (.26, 1.0, .18)], .012, (.7, .7, .7)); b.box((0, .86, -.24), (.09, .035, .13), 'RUBBER', dark, 1); b.box((0, .72, .62), (.17, .012, .12), 'METAL', (.25, .25, .25))
    for sx in (-.17, .17): b.box((sx, .84, .62), (.006, .12, .12), 'METAL', (.3, .3, .3))
    for sz in (.50, .74): b.box((0, .84, sz), (.17, .12, .006), 'METAL', (.3, .3, .3))
    m.add(b, (x, 0, z), rot)
def things(m, kind, x0, x1, z0, z1, top, dx): # what makes a house look lived in
    r = random.Random(100 + kind); W = x1 - x0; steel = (.66, .66, .64); front = z1 + .02
    for s, X in ((1, x1), (-1, x0)): # vents, pipes with brackets, meters and conduit on the side walls
        for y, z in ((2.55, -1.6), (2.55, -5.2)) + (((5.35, -2.4),) if top > 5 else ()): m.cyl((X, y, z), (X + s * .07, y, z), .085, .075, 12, 'METAL', steel); m.cyl((X + s * .07, y - .02, z), (X + s * .11, y - .02, z), .095, .06, 12, 'METAL', steel)
        for z in (z0 + .35, z1 - .5):
            m.cyl((X + s * .07, .1, z), (X + s * .07, top - .15, z), .04, .04, 8, 'METAL', (.58, .55, .50))
            for y in range(1, int(top), 2): m.box((X + s * .05, y, z), (.05, .02, .06), 'METAL', steel)
        m.tube([V(X + s * .22, .62, -(z1 - z0) * .5 - .2), V(X + s * .10, 1.4, -(z1 - z0) * .5 - .25), V(X + s * .06, 2.5, -(z1 - z0) * .5 - .25)], .035, 6, 'METAL', (.80, .79, .74))
    m.box((x0 - .07, 1.6, -1.45), (.07, .16, .12), 'METAL', steel); m.cyl((x0 - .14, 1.62, -1.45), (x0 - .16, 1.62, -1.45), .08, .08, 14, 'GLASS'); m.tube([V(x0 - .05, 1.75, -1.45), V(x0 - .05, top - .3, -1.45)], .018, 5, 'METAL', (.3, .3, .3))
    m.cyl((x1 + .02, top - .8, -1.1), (x1 + .30, top - .7, -.9), .02, .02, 6, 'GALV'); c = V(x1 + .34, top - .66, -.84); n = 14; rim = [c + V(.05, math.cos(6.283 * k / n) * .23, math.sin(6.283 * k / n) * .23) for k in range(n)]; m.mesh([c - V(.04, 0, 0)] + rim, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)] + [(0, 1 + (k + 1) % n, 1 + k) for k in range(n)], 'METAL', (.82, .82, .80)) # satellite dish
    if dx is not None: # entrance: letter box, name plate, intercom, umbrella stand, pots
        m.box((dx - .78, 1.45, front + .03), (.11, .06, .025), 'ROCK', (.75, .73, .70)); m.box((dx - .78, 1.28, front + .02), (.05, .07, .02), 'METAL', (.12, .12, .12)); m.box((dx + .82, 1.25, front + .07), (.18, .13, .08), 'METAL', r.choice([(.55, .06, .04), (.12, .12, .13), (.75, .74, .70)])); m.cyl((dx + .80, .33, front + .35), (dx + .80, .78, front + .35), .09, .10, 10, 'METAL', (.2, .2, .22))
        for k in range(3): a = r.uniform(-.2, .2); m.cyl((dx + .80 + a * .2, .40, front + .35), (dx + .80 + a, 1.12, front + .33), .025, .018, 6, 'WOOD', r.choice([(.1, .15, .4), (.6, .6, .62), (.45, .05, .08)]))
        for k in range(4): pot(m, dx + (-1.25 - .34 * k if kind != 2 else 1.15), front + .24 + r.uniform(0, .1) + (.32 * k if kind == 2 else 0), r.uniform(.8, 1.3), r)
        for k in range(3): m.box((dx - .5 + k * .5, .485, front + .56), (.21, .012, .10), 'ROCK', (.45, .44, .42))
    bicycle(m, x1 - .55, front + .75, r.uniform(-.25, .25) + 1.4, r.choice([(.45, .05, .05), (.10, .16, .35), (.62, .62, .60)])) if kind in (0, 3, 4) else bicycle(m, x0 + .7, front + .7, 1.7, (.12, .26, .2))
    if kind in (0, 4): # washing on the balcony
        b0, b1 = (.9, 4.2) if kind == 0 else (-4.2, 1.6); m.cyl((b0 + .1, 5.05, .78), (b1 - .1, 5.05, .78), .014, .014, 6, 'GALV')
        for b in (b0 + .3, b1 - .3): m.cyl((b, 5.05, .78), (b, 5.5, .05), .012, .012, 5, 'GALV')
        x = b0 + .35
        while x < b1 - .7: w = r.uniform(.28, .62); h = r.uniform(.35, .75); m.box((x + w / 2, 5.03 - h / 2, .78), (w / 2, h / 2, .012), 'SIDING', r.choice([(.85, .85, .83), (.50, .62, .78), (.80, .55, .50), (.86, .80, .60), (.35, .38, .42)]), 6); x += w + r.uniform(.05, .25)
        n = int((b1 - b0) / .5)
        for k in range(n + 1): m.box((b0 + (b1 - b0) * k / n, 3.72, 1.205), (.012, .43, .008), 'METAL', steel)
    if kind == 2: # timber lattice, rain chain and hanging bulb under the deep eaves
        for k in range(17): m.box((-4.05 + k * .105, 1.7, front + .05), (.016, 1.0, .02), 'WOOD', (.24, .15, .10))
        for y in (.75, 1.7, 2.65): m.box((-3.21, y, front + .045), (.88, .02, .025), 'WOOD', (.24, .15, .10))
        for k in range(20): m.cyl((x1 + .7, 2.6 - k * .125, z1 + .8), (x1 + .7, 2.53 - k * .125, z1 + .8), .045, .02, 7, 'METAL', (.30, .18, .12))
        for k in range(int(W / .45)): m.box((x0 + .2 + k * .45, 2.92, z1 + .48), (.03, .04, .47), 'WOOD', (.30, .20, .13)) # rafters
def window_flat(m, x, y, z, w, h, ax, s, seed=0, **k):
    def P(a, b, d): return (x + a * s, y + b, z + d * s) if ax == 'z' else (x + d * s, y + b, z - a * s)
    m.poly([P(-w / 2, -h / 2, .02), P(w / 2, -h / 2, .02), P(w / 2, h / 2, .02), P(-w / 2, h / 2, .02)], 'HOUSEWIN', (1, 1, 1), int(seed) & 63 | int(w * 10) << 6 | int(h * 10) << 12, [(0, 0), (w, 0), (w, h), (0, h)])

# ------------------------------------------------------------ street furniture, shrine, bridges
def pole(lod):
    m = M(); c = (.46, .45, .43); m.cyl((0, -.5, 0), (0, 11, 0), .17, .11, 14, 'CONCRETE', c)
    arm = scanned('modular_electricity_poles', 'connection_large_01', 25, [2600, 420][lod]); [m.scan(arm, (0, y, 0), 0, 2.05) for y in (9.80, 9.00)] # its insulators meet the wires hung in src/land.cpp
    m.scan(scanned('modular_electricity_poles', 'transformer_01', 25, [1500, 260][lod]), (0, 7.75, 0), 0, 1.75); m.box((0, 7.0, .13), (.5, .045, .045), 'GALV')
    m.box((0, 1.6, .165), (.13, .8, .012), 'PLASTIC' if 0 else 'METAL', (.75, .60, .05)); m.box((-.2, 5.6, .0), (.10, .2, .14), 'METAL', (.6, .6, .58))
    for k in range(9): m.cyl((0, 2.6 + k * .5, 0), ((.34 if k & 1 else -.34), 2.6 + k * .5, 0), .012, .012, 5, 'GALV')
    return m
def torii():
    m = M(); red = (.72, .085, .035)
    for x in (-2.6, 2.6):
        m.cyl((x * 1.05, .35, 0), (x * .965, 6.1, 0), .27, .23, 24, 'WOOD', red, 1); m.cyl((x * 1.055, -.4, 0), (x * 1.05, .55, 0), .34, .31, 24, 'WOOD', (.02, .02, .02)); m.cyl((x * .967, 5.95, 0), (x * .965, 6.12, 0), .31, .31, 24, 'WOOD', (.02, .02, .02))
    m.box((0, 4.75, 0), (3.35, .20, .13), 'WOOD', red, 1); m.box((0, 5.4, 0), (.28, .46, .06), 'WOOD', (.04, .03, .03)); m.box((0, 5.4, .065), (.20, .37, .01), 'METAL', (.75, .55, .12))
    for sgn, y, h, l, col, dp in ((1, 6.12, .34, 3.75, red, .19), (1, 6.46, .20, 4.05, (.03, .03, .03), .30)):
        n = 14; top = []; bot = []
        for k in range(n + 1): u = k / n * 2 - 1; c = .42 * abs(u) ** 2.6; bot.append((u * l, y + c)); top.append((u * (l + .10), y + c + h))
        for k in range(n):
            a, b, c, d = bot[k], bot[k + 1], top[k + 1], top[k]; par = 1 if col is red else 0
            for z, o in ((dp, 1), (-dp, -1)): m.poly([(a[0], a[1], z), (b[0], b[1], z), (c[0], c[1], z), (d[0], d[1], z)][::o], 'WOOD', col, par)
            m.poly([(d[0], d[1], dp), (c[0], c[1], dp), (c[0], c[1], -dp), (d[0], d[1], -dp)], 'WOOD', col, par); m.poly([(a[0], a[1], -dp), (b[0], b[1], -dp), (b[0], b[1], dp), (a[0], a[1], dp)], 'WOOD', col, par)
        for e, o in ((0, 1), (-1, -1)): a, d = bot[e], top[e]; m.poly([(a[0], a[1], -dp), (a[0], a[1], dp), (d[0], d[1], dp), (d[0], d[1], -dp)][::o], 'WOOD', col)
    return m
def lantern():
    m = M(); g = (.52, .51, .48); m.cyl((0, -.2, 0), (0, .22, 0), .42, .38, 6, 'ROCK', g, smooth=False); m.cyl((0, .22, 0), (0, 1.15, 0), .14, .14, 12, 'ROCK', g); m.cyl((0, 1.15, 0), (0, 1.32, 0), .20, .36, 6, 'ROCK', g, smooth=False)
    for k in range(6): a = k * 1.0472; m.box((math.cos(a) * .24, 1.5, math.sin(a) * .24), (.035, .18, .035), 'ROCK', g, 0, -a)
    m.cyl((0, 1.34, 0), (0, 1.66, 0), .17, .17, 6, 'EMISSIVE', (1, .66, .30), 70, smooth=False); m.cyl((0, 1.68, 0), (0, 1.94, 0), .52, .14, 6, 'ROCK', g, smooth=False); m.cyl((0, 1.94, 0), (0, 2.16, 0), .10, .02, 8, 'ROCK', g); return m
def shrine():
    m = M(); w = (.36, .22, .14); red = (.70, .09, .04); m.box((0, .5, -4), (5.4, .55, 4.4), 'ROCK', (.55, .54, .50))
    for k in range(5): m.box((0, .1 + k * .2, 1.7 - k * .34), (1.9, .12, .22), 'ROCK', (.60, .59, .55))
    m.box((0, 1.13, -4), (5.0, .08, 4.0), 'WOOD', (.44, .30, .20)); walls(m, -3.6, 3.6, -7, -2.2, 1.2, 4.3, 0, w, 'WOOD')
    for x in (-4.6, -1.7, 1.7, 4.6):
        for z in (-.6, -7.4): m.cyl((x, 1.2, z), (x, 4.4, z), .17, .17, 14, 'WOOD', red, 1)
    for x in (-2.7, 2.7): m.poly([(x - .75, 1.5, -2.17), (x + .75, 1.5, -2.17), (x + .75, 3.7, -2.17), (x - .75, 3.7, -2.17)], 'HOUSEWIN', (1, 1, 1), 5 | 15 << 6 | 22 << 12, [(0, 0), (1.5, 0), (1.5, 2.2), (0, 2.2)])
    m.box((0, 2.6, -2.18), (1.5, 1.35, .02), 'EMISSIVE', (1, .60, .26), 9)
    for x in (-1.5, -.75, 0, .75, 1.5): m.box((x, 2.6, -2.14), (.045, 1.4, .03), 'WOOD', w)
    for y in (1.5, 2.1, 2.7, 3.3, 3.9): m.box((0, y, -2.14), (1.5, .03, .03), 'WOOD', w)
    for z in (-.6, -7.4): m.box((0, 4.35, z), (5.1, .14, .12), 'WOOD', red, 1)
    for x in range(-10, 11):
        for z, sg in ((.15, 1), (-8.15, -1)): m.box((x * .5, 4.02, z), (.045, .05, .75), 'WOOD', w)
    roof(m, -4.6, 4.6, -7.4, -.6, 4.6, 3.3, 1.5, 'tile', (.13, .15, .14), True); m.cyl((-3.2, 3.95, -.45), (3.2, 3.95, -.45), .16, .16, 12, 'WOOD', (.72, .62, .38))
    for x in (-1.6, 0, 1.6): m.poly([(x - .16, 3.8, -.27), (x + .16, 3.8, -.27), (x + .22, 3.3, -.27), (x - .22, 3.3, -.27)], 'SIDING', (1, 1, 1), 1)
    m.box((0, 1.55, .2), (.8, .35, .35), 'WOOD', w); return m
def mirror(): # orange convex corner mirror
    m = M(); m.cyl((0, -.4, 0), (0, 2.9, 0), .045, .045, 10, 'METAL', (.86, .30, .03)); n = 28; c = V(0, 2.55, .16); rad = .42; vs = [c + V(0, 0, .10)]
    for j in (1, 2, 3):
        for k in range(n): a = k * 6.28318 / n; r = rad * j / 3; vs.append(c + V(math.cos(a) * r, math.sin(a) * r, .10 * (1 - (j / 3) ** 2)))
    f = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    for j in (0, 1): f += [(1 + j * n + k, 1 + (j + 1) * n + k, 1 + (j + 1) * n + (k + 1) % n, 1 + j * n + (k + 1) % n) for k in range(n)]
    m.mesh(vs, f, 'GALV', (1, 1, 1), 1); m.cyl(c - V(0, 0, .07), c + V(0, 0, .02), .46, .46, n, 'METAL', (.86, .30, .03)); m.box((0, 2.55, .06), (.05, .05, .08), 'METAL', (.3, .3, .3)); m.box((0, 3.06, .2), (.40, .015, .16), 'METAL', (.86, .30, .03)); return m
def fan(): # tunnel jet fans, a pair
    m = M()
    for x in (-.75, .75):
        m.cyl((x, 0, -2.0), (x, 0, 2.0), .62, .62, 24, 'METAL', (.62, .63, .63), caps=False); m.cyl((x, 0, -2.0), (x, 0, -2.25), .62, .72, 24, 'METAL', (.45, .46, .46), caps=False); m.cyl((x, 0, 2.0), (x, 0, 2.25), .62, .72, 24, 'METAL', (.45, .46, .46), caps=False)
        for z in (-1.6, 1.6): m.cyl((x, 0, z), (x, 0, z + .02), .60, .60, 24, 'METAL', (.04, .04, .04)); m.cyl((x, 0, z - .2), (x, 0, z + .22), .17, .17, 12, 'METAL', (.5, .5, .5))
        for z in (-1.2, 1.2):
            for q in (-.35, .35): m.box((x + q, .85, z), (.03, .35, .05), 'GALV')
    return m
def vending(col, par):
    m = M(); m.box((0, .93, 0), (.50, .92, .36), 'METAL', col); m.poly([(-.46, .08, .368), (.46, .08, .368), (.46, 1.80, .368), (-.46, 1.80, .368)], 'SIGN', (1, 1, 1), 34, [((par * 512 + 3) / 4096, 4093 / 4096), ((par * 512 + 509) / 4096, 4093 / 4096), ((par * 512 + 509) / 4096, 3587 / 4096), ((par * 512 + 3) / 4096, 3587 / 4096)]); return m
def konbini():
    m = M(); W, D = 16, 11; walls(m, -W / 2, W / 2, -D, 0, .1, 4.2, 1, (.86, .86, .84)); m.box((0, 4.26, -D / 2), (W / 2 + .1, .1, D / 2 + .1), 'CONCRETE', (.5, .5, .5)); m.box((0, .1, .9), (W / 2 + .3, .1, 1.0), 'CONCRETE', (.6, .6, .58)); m.box((0, 3.72, .30), (W / 2 + .1, .48, .28), 'METAL', (.85, .87, .86))
    for y, h, c, p in ((4.02, .10, (.05, .62, .28), 26), (3.72, .17, (.95, .97, 1), 34), (3.42, .10, (.05, .35, .85), 26)): m.box((0, y, .59), (W / 2 + .08, h, .012), 'EMISSIVE', c, p)
    m.poly([(-W / 2 + .4, .22, .02), (W / 2 - .4, .22, .02), (W / 2 - .4, 3.2, .02), (-W / 2 + .4, 3.2, .02)], 'HOUSEWIN', (1, 1, 1), 63 | 1 << 20, [(0, 0), (W - .8, 0), (W - .8, 2.98), (0, 2.98)])
    for k in range(9): m.box((-W / 2 + .4 + k * (W - .8) / 8, 1.71, .05), (.035, 1.5, .05), 'METAL', (.70, .71, .72))
    m.box((0, 3.22, .05), (W / 2 - .4, .05, .06), 'METAL', (.70, .71, .72)); m.box((-5.2, 1.0, .9), (.55, .85, .32), 'METAL', (.7, .7, .68)); m.box((6.6, .8, .75), (.45, .62, .35), 'METAL', (.75, .1, .08))
    for x in (-4, 0, 4): m.box((x, 3.2, .9), (.6, .03, .12), 'EMISSIVE', (.9, .97, 1), 80)
    for x in (-5, 1, 5): m.box((x, 4.8, -6), (1.1, .5, .7), 'METAL', (.6, .61, .6)); m.cyl((x, 5.3, -6), (x, 5.34, -6), .4, .4, 14, 'METAL', (.1, .1, .1))
    return m
def busstop():
    m = M(); m.box((0, 2.55, -.6), (2.1, .05, .85), 'METAL', (.2, .22, .24)); m.box((0, 1.3, -1.35), (2.0, 1.1, .02), 'GLASS')
    for x in (-2, 2): m.box((x, 1.27, -1.35), (.05, 1.27, .05), 'METAL', (.2, .22, .24)); m.box((x, 1.27, .15), (.05, 1.27, .05), 'METAL', (.2, .22, .24))
    m.box((0, .45, -1.0), (1.5, .04, .22), 'WOOD', (.42, .28, .18)); m.box((0, .22, -1.0), (1.2, .2, .04), 'METAL', (.3, .3, .3)); m.box((0, 2.47, -.6), (1.4, .02, .06), 'EMISSIVE', (.9, .96, 1), 90); return m

# ------------------------------------------------------------ traffic
def vehicle(prof, hw, glass, tum, belt, wheels, wr, front, rear, extra=None, ground=.22):
    """Body lofted from a side profile [(z, y)...] front-top-rear-bottom; tum pulls the cabin in above the belt line."""
    m = M(); top = max(p[1] for p in prof); X = lambda z, y: hw * (1 - tum * max(0, (y - belt) / (top - belt)) ** 1.35) * (1 - .035 * (1 if y < belt * .55 else 0)); N = len(prof); xs = (-1, -.62, 0, .62, 1); crown = lambda u: .035 * (1 - u * u)
    for i in range(N):
        a, b = prof[i], prof[(i + 1) % N]
        for u0, u1 in zip(xs, xs[1:]):
            bulge = lambda z, y, u: (X(z, y) * u, y + (crown(u) if y > top - .05 else 0), z + (crown(u) * 1.2 * (1 if z > 0 else -1) if y <= top - .05 and abs(z) > .8 * max(abs(q[0]) for q in prof) else 0))
            low = a[1] <= ground + .02 and b[1] <= ground + .02; m.poly([bulge(*a, u1), bulge(*a, u0), bulge(*b, u0), bulge(*b, u1)], 'RUBBER' if low else 'VPAINT', (1, 1, 1), 1 if low else 0, None, not low)
    for s in (-1, 1): p = [(X(z, y) * s, y, z) for z, y in prof]; m.poly(p[::-1] if s < 0 else p, 'VPAINT')
    def side(pts, mat, col=(1, 1, 1), par=0, off=.006):
        for s in (-1, 1):
            c = [(s * (X(z, y) + off), y, z) for z, y in pts]; a = sum(p[2] * q[1] - q[2] * p[1] for p, q in zip(c, c[1:] + c[:1])); m.poly(c if (a > 0) != (s > 0) else c[::-1], mat, col, par)
    for g in glass: side(g, 'GLASS')
    for wz in wheels:
        n = 22; arch = [(wz + math.cos(math.pi * 2 * k / n) * (wr + .065), max(ground - .01, wr + math.sin(math.pi * 2 * k / n) * (wr + .065))) for k in range(n)]; side(arch, 'RUBBER', (1, 1, 1), 1, .004)
        for s in (-1, 1): m.tube([(s * (X(wz, .5) + .012), max(ground, wr + math.sin(math.pi * k / 12) * (wr + .08)), wz + math.cos(math.pi * k / 12) * (wr + .08)) for k in range(13)], .02, 5, 'VPAINT')
    for kind, x, y, z, w, h, d in front + rear:
        for s in ((-1, 1) if x else (1,)): mat, col, par = {'head': ('LAMP', (1, 1, 1), 0), 'tail': ('LAMP', (1, .04, .02), 1), 'amber': ('LAMP', (1, .45, .04), 2), 'black': ('RUBBER', (1, 1, 1), 1), 'glass': ('GLASS', (1, 1, 1), 0), 'chrome': ('GALV', (1, 1, 1), 0), 'plate': ('METAL', (.85, .85, .82), 0), 'paint': ('VPAINT', (1, 1, 1), 0)}[kind]; m.box((x * s, y, z), (w, h, d), mat, col, par)
    for s in (-1, 1): z = glass[0][0][0] if glass else 0; m.box((s * (X(z, belt) + .13), belt + .10, z - .12), (.10, .085, .05), 'VPAINT'); m.box((s * (X(z, belt) + .13), belt + .10, z - .175), (.085, .07, .008), 'GLASS')
    for s in (-1, 1): # wheels: tyre, rim dish and spokes
        x1 = s * (hw - .035); x0 = s * (hw - .24)
        for wz in wheels:
            m.cyl((x0, wr, wz), (x1 - s * .02, wr, wz), wr, wr, 26, 'RUBBER', par=1); m.cyl((x1 - s * .02, wr, wz), (x1, wr, wz), wr, wr * .93, 26, 'RUBBER', par=1); m.cyl((x1, wr, wz), (x1 + s * .004, wr, wz), wr * .66, wr * .63, 22, 'RIM', par=2)
            for k in range(8): a = k * math.pi / 4; m.cyl((x1 + s * .005, wr + math.sin(a) * wr * .42, wz + math.cos(a) * wr * .42), (x1 + s * .008, wr + math.sin(a) * wr * .42, wz + math.cos(a) * wr * .42), wr * .10, wr * .10, 8, 'RUBBER', par=1)
            m.cyl((x1, wr, wz), (x1 + s * .02, wr, wz), wr * .16, wr * .13, 12, 'RIM', par=1)
    if extra: extra(m)
    return m
def slab(m, z0, y0, z1, y1, w0, w1, mat='GLASS', off=.012): # windscreen or rear window lying on a sloping panel
    n = V(0, z0 - z1, y1 - y0).normalized(); n = n if n.z * (z0 + z1) > 0 else -n; K = 8; row = lambda y, z, w: [V(w * u, y, z) + n * (off + .05 * (1 - u * u)) for u in [k * 2 / K - 1 for k in range(K + 1)]]; a, b = row(y0, z0, w0), row(y1, z1, w1); f = [(k, k + 1, K + 2 + k, K + 1 + k) for k in range(K)]
    m.mesh(a + b, f if z0 + z1 > 0 else [q[::-1] for q in f], mat)
    for r0, r1, s in ((a, b, 1), (b, a, 1)): m.mesh([p for q in r0 for p in (q, q - n * (off + .06))], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(K)], 'RUBBER', (1, 1, 1), 1)
    for k in (0, K): m.mesh([a[k], b[k], b[k] - n * .02, a[k] - n * .02], [(0, 1, 2, 3)], 'RUBBER', (1, 1, 1), 1)
def taxi():
    prof = [(2.12, .55), (2.16, .78), (2.02, .98), (1.30, 1.10), (.62, 1.68), (.25, 1.74), (-1.35, 1.72), (-1.78, 1.58), (-2.08, 1.06), (-2.14, .75), (-2.10, .24), (2.02, .24)]
    def ex(m): slab(m, 1.24, 1.145, .67, 1.635, .70, .60); slab(m, -2.02, 1.12, -1.80, 1.53, .66, .58); m.box((0, 1.83, .15), (.24, .075, .09), 'EMISSIVE', (1, .55, .12), 60); m.box((0, 1.76, .15), (.20, .02, .08), 'RUBBER', par=1)
    return vehicle(prof, .845, [[(1.02, 1.12), (.55, 1.55), (.02, 1.60), (.02, 1.09)], [(-.06, 1.09), (-.06, 1.60), (-.95, 1.59), (-.95, 1.09)], [(-1.03, 1.09), (-1.03, 1.58), (-1.55, 1.53), (-1.80, 1.12)]], .19, 1.05, (1.33, -1.33), .32, [('head', .62, .80, 2.10, .17, .075, .05), ('amber', .74, .62, 2.09, .06, .04, .05), ('black', 0, .62, 2.13, .50, .10, .03), ('chrome', 0, .80, 2.155, .36, .012, .02), ('black', 0, .36, 2.08, .72, .07, .04), ('plate', 0, .47, 2.155, .165, .083, .01)], [('tail', .74, .98, -2.06, .07, .22, .05), ('amber', .74, .70, -2.10, .07, .05, .05), ('plate', 0, .86, -2.13, .165, .083, .015), ('black', 0, .36, -2.10, .74, .08, .04)], ex)
def van():
    prof = [(2.30, .50), (2.33, .85), (2.18, 1.08), (1.42, 1.86), (1.05, 1.96), (-2.22, 1.97), (-2.32, 1.80), (-2.37, .70), (-2.32, .27), (2.22, .27)]
    def ex(m): slab(m, 2.10, 1.15, 1.47, 1.80, .74, .68); m.poly([(-.70, 1.15, -2.366), (-.70, 1.78, -2.336), (.70, 1.78, -2.336), (.70, 1.15, -2.366)], 'GLASS')
    return vehicle(prof, .87, [[(1.75, 1.14), (1.18, 1.76), (.72, 1.78), (.72, 1.12)], [(.60, 1.12), (.60, 1.78), (-.72, 1.79), (-.72, 1.12)], [(-.84, 1.12), (-.84, 1.79), (-2.10, 1.79), (-2.14, 1.12)]], .12, 1.08, (1.42, -1.28), .33, [('head', .64, .86, 2.29, .18, .10, .05), ('black', 0, .74, 2.32, .44, .07, .03), ('chrome', 0, .90, 2.33, .44, .015, .02), ('black', 0, .40, 2.28, .78, .08, .04), ('plate', 0, .54, 2.335, .165, .083, .01)], [('tail', .79, 1.02, -2.33, .055, .30, .05), ('plate', 0, .84, -2.375, .165, .083, .015), ('black', 0, .40, -2.33, .80, .08, .05)], ex)
def keitruck():
    prof = [(1.62, .42), (1.67, .78), (1.62, 1.02), (1.36, 1.66), (1.15, 1.75), (.28, 1.75), (.22, 1.66), (.20, .60), (.20, .30), (1.55, .30)]
    def ex(m):
        slab(m, 1.625, 1.05, 1.385, 1.61, .63, .60); m.poly([(-.55, 1.12, .195), (-.55, 1.6, .205), (.55, 1.6, .205), (.55, 1.12, .195)], 'GLASS'); w = (1, 1, 1); m.box((0, .66, -.80), (.71, .03, .97), 'VPAINT', w)
        for s in (-1, 1): m.box((s * .70, .83, -.80), (.015, .15, .97), 'VPAINT', w); [m.box((s * .72, .83, -1.6 + k * .4), (.01, .13, .015), 'VPAINT', w) for k in range(5)]
        m.box((0, .83, -1.77), (.71, .15, .015), 'VPAINT', w); m.box((0, .83, .15), (.71, .15, .015), 'VPAINT', w); m.tube([(-.68, .9, .13), (-.68, 1.72, .13), (.68, 1.72, .13), (.68, .9, .13)], .02, 6, 'VPAINT', w); m.box((0, .50, -.80), (.35, .09, .97), 'RUBBER', par=1)
        for x, y, z, h, c in ((-.3, .95, -.4, .26, (.10, .25, .5)), (.28, .88, -.5, .19, (.55, .40, .22)), (.1, .86, -1.3, .17, (.55, .40, .22))): m.box((x, y, z), (.26, h, .22), 'SIDING', c, 6)
        for s in (-1, 1): m.cyl((s * .56, .28, -1.13), (s * .705, .28, -1.13), .33, .33, 16, 'RUBBER', par=1)
    return vehicle(prof, .72, [[(1.46, 1.06), (1.28, 1.58), (.42, 1.60), (.42, 1.06)]], .08, 1.0, (1.05,), .28, [('head', .52, .74, 1.63, .13, .07, .04), ('amber', .52, .60, 1.64, .12, .03, .03), ('black', 0, .74, 1.655, .30, .05, .02), ('black', 0, .40, 1.62, .66, .08, .03), ('plate', 0, .52, 1.665, .165, .083, .01)], [('tail', .60, .56, -1.77, .08, .045, .02), ('plate', 0, .56, -1.775, .165, .083, .01)], ex)
def boxtruck():
    prof = [(3.38, .50), (3.42, 1.05), (3.36, 1.40), (3.05, 2.18), (2.80, 2.28), (1.62, 2.28), (1.58, .95), (1.58, .42), (3.32, .42)]
    def ex(m):
        slab(m, 3.365, 1.46, 3.10, 2.10, .92, .86); m.box((0, 1.95, -1.12), (1.10, 1.20, 2.58), 'SIDING', (.95, .95, .93), 4); m.box((0, .62, -1.1), (.42, .13, 2.5), 'RUBBER', par=1)
        for s in (-1, 1): m.box((s * .98, .52, -.35), (.03, .16, .85), 'METAL', (.6, .6, .6)); [m.box((s * 1.105, .80, -3.5 + k * 1.2), (.01, .035, .06), 'LAMP', (1, .45, .04), 2) for k in range(5)]; m.box((s * 1.09, 1.95, -3.69), (.025, 1.2, .025), 'METAL', (.6, .62, .62)); [m.cyl((s * .62, .40, z), (s * 1.0, .40, z), .40, .40, 20, 'RUBBER', par=1) for z in (-2.2,)]
        m.box((0, 1.95, -3.71), (.012, 1.12, .01), 'RUBBER', par=1); [m.cyl((x, .9, -3.73), (x, 3.0, -3.73), .015, .015, 6, 'GALV') for x in (-.35, .35)]; m.box((0, .42, -3.62), (1.05, .07, .05), 'METAL', (.6, .6, .6)); m.box((0, 3.18, 1.2), (.9, .03, .2), 'VPAINT') if 0 else None
    return vehicle(prof, 1.02, [[(3.18, 1.48), (2.96, 2.08), (1.95, 2.10), (1.95, 1.48)]], .06, 1.4, (2.45,), .40, [('head', .76, .86, 3.40, .18, .10, .04), ('amber', .93, .86, 3.37, .05, .10, .05), ('black', 0, .92, 3.42, .52, .08, .02), ('black', 0, .56, 3.39, 1.0, .10, .04), ('plate', 0, .62, 3.44, .165, .083, .01)], [('tail', .85, .60, -3.70, .16, .06, .03), ('plate', 0, .62, -3.71, .165, .083, .01)], ex, .42)
def bus():
    prof = [(5.32, .45), (5.38, 1.10), (5.30, 1.45), (5.12, 2.85), (4.95, 3.02), (-5.10, 3.02), (-5.24, 2.85), (-5.30, 1.2), (-5.26, .38), (5.26, .38)]; gl = [[(5.10, 1.35), (4.98, 2.35), (4.35, 2.35), (4.35, 1.35)]] + [[(4.2 - k * 1.55, 1.35), (4.2 - k * 1.55, 2.35), (2.78 - k * 1.55, 2.35), (2.78 - k * 1.55, 1.35)] for k in range(6)]
    def ex(m):
        slab(m, 5.30, 1.40, 5.16, 2.52, 1.08, 1.05); m.box((0, 2.74, 5.155), (.85, .13, .02), 'EMISSIVE', (1, .52, .10), 70); m.poly([(-.9, 1.5, -5.302), (-.9, 2.4, -5.275), (.9, 2.4, -5.275), (.9, 1.5, -5.302)], 'GLASS'); m.box((0, 3.10, -1.5), (.8, .10, 1.4), 'VPAINT', (1, 1, 1)); [m.box((s * 1.17, .95, 0), (.012, .10, 5.1), 'EMISSIVE' if 0 else 'METAL', (.10, .42, .20)) for s in (-1, 1)]
    return vehicle(prof, 1.165, gl, .04, 1.3, (3.05, -2.55), .47, [('head', .88, .82, 5.35, .17, .09, .05), ('amber', .88, .64, 5.34, .15, .04, .05), ('black', 0, .50, 5.33, 1.1, .08, .04), ('plate', 0, .72, 5.385, .165, .083, .01)], [('tail', 1.02, 1.1, -5.29, .07, .28, .03), ('plate', 0, .8, -5.31, .165, .083, .01), ('black', 0, .48, -5.29, 1.1, .09, .04)], ex, .38)

FRONT = [MAT[k] for k in 'OFFICE APARTMENT SHOP CURTAIN HOUSEWIN GLASS EMISSIVE SIGN SCREEN LAMP SHOJI'.split()] # what lies on a wall, not under it
def apart(vs, idx, step, near=.003):
    """Faces are drawn from both sides, so two that lie in one plane would flicker through each other. Moves them out of it: the two faces of a wall without thickness each to its own side, and what lies on a wall in front of it."""
    X = np.array([v[:6] for v in vs], float).reshape(-1, 6); T = np.array(idx).reshape(-1, 3); P = X[T, :3]; g = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); area = np.linalg.norm(g, axis=1) / 2; ok = area > .002; T, P, g, area = T[ok], P[ok], g[ok], area[ok]
    if not len(T): return 0
    n = g / (2 * area[:, None]); big = np.abs(n).argmax(1); face = np.sign(n[np.arange(len(n)), big]); c = n * face[:, None]; d = (c * P.mean(1)).sum(1); look = [(vs[t[0]][8], *(round(q, 3) for q in vs[t[0]][9:12])) for t in T]; push = {}
    order = np.lexsort((d, *np.round(c / .004).T)); cut = np.nonzero((np.abs(np.diff(np.round(c[order] / .004), axis=0)).max(1) > 0) | (np.diff(d[order]) > near))[0] + 1; B = np.array([(a, b, 1 - a - b) for a, b in ((1/3, 1/3), (.1, .1), (.8, .1), (.1, .8), (.45, .45), (.45, .1), (.1, .45), (.25, .25), (.5, .25), (.25, .5))])
    for G in np.split(order, cut):
        if len(G) < 2: continue
        m = c[G[0]]; u = np.cross(m, (0, 1, 0) if abs(m[1]) < .8 else (1, 0, 0)); u /= np.linalg.norm(u); q = np.stack([P[G] @ u, P[G] @ np.cross(m, u)], -1); lo, hi = q.min(1), q.max(1); rep = list(range(len(G))); at = {}
        def root(i):
            while rep[i] != i: rep[i] = rep[rep[i]]; i = rep[i]
            return i
        for i, t in enumerate(G): # triangles that share a corner and look the same are one piece
            for v in T[t]: k = (*np.round(X[v, :3], 3), face[t], look[t]); j = at.setdefault(k, i); rep[root(i)] = root(j)
        w = [np.nonzero(((lo < hi[i] - .01) & (hi > lo[i] + .01)).all(1))[0] for i in range(len(G))]; I = np.repeat(np.arange(len(G)), [len(k) for k in w]); J = np.concatenate(w); far = np.array([root(i) for i in range(len(G))]); k = far[I] != far[J]; I, J = I[k], J[k]
        if not len(I): continue
        S = np.einsum('kb,ibx->ikx', B, q)[I]; Q = q[J]; e = lambda a, b: (Q[:, b, 0] - Q[:, a, 0])[:, None] * (S[..., 1] - Q[:, a, 1][:, None]) - (Q[:, b, 1] - Q[:, a, 1])[:, None] * (S[..., 0] - Q[:, a, 0][:, None]); E = np.stack([e(0, 1), e(1, 2), e(2, 0)]); hit = ((E > 1e-5).all(0) | (E < -1e-5).all(0)).any(1)
        size = {}; [size.__setitem__(far[i], size.get(far[i], 0) + area[t]) for i, t in enumerate(G)]; over = {}; base = set()
        for i, j in {(far[a], far[b]) for a, b in zip(I[hit], J[hit])}:
            if face[G[i]] != face[G[j]]: base |= {i, j}
            else: over.setdefault(i, set()).add(j); over.setdefault(j, set()).add(i)
        off = {}
        for i in sorted(base | set(over), key=lambda i: (look[G[i]][0] & 255 in FRONT, -size[i], i)): off[i] = min(5, max([int(i in base)] + [off[j] + 1 for j in over.get(i, ()) if j in off]))
        for i, t in enumerate(G):
            if off.get(far[i]): [push.setdefault(v, {}).__setitem__((*np.round(n[t], 2),), n[t] * off[far[i]] * step) for v in T[t]]
    for v, ways in push.items(): X[v, :3] += sum(ways.values()); vs[v] = (*X[v, :3].tolist(), *vs[v][3:])
    return len(push)
def write(path):
    print('moved out of a shared plane:', sum(apart(o[1], o[2], (.005, .012, .030)[int(o[0][-1])]) for o in OUT if o[3] and not o[3].get('leaf')), 'corners')
    with open(path, 'wb') as o:
        o.write(b'NSM1' + struct.pack('<I', len(OUT)))
        for name, vs, idx, _ in OUT:
            o.write(name.encode().ljust(24, b'\0') + struct.pack('<II', len(vs), len(idx)))
            for v in vs: o.write(struct.pack('<3f2h2fI4B', *v[:3], *octa(v[3:6]), *v[6:8], v[8], *(max(0, min(255, round(c * 255))) for c in v[9:12]), 255))
            o.write(struct.pack(f'<{len(idx)}I', *idx))
    print('wrote', path, os.path.getsize(path) // 1024, 'KB')

if __name__ == '__main__':
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
    for v in (0, 1):
        for l in range(3): emit(f'cedar{v}_{l}', cedar(l, 31 + v * 5), leaf=True)
        for l in range(3): emit(f'pine{v}_{l}', pine(l, 12 + v * 7), leaf=True)
        for l in range(3): emit(f'maple{v}_{l}', broad(l, 5 + v * 9, 8.8 - v * 2.4, 1 + .25 * v, 1.05), leaf=True)
    for l in range(2): emit(f'bush0_{l}', bush(l, 3), leaf=True); emit(f'bamboo0_{l}', bamboo(l, 4), leaf=True)
    emit('grass0_0', grass(1, 70, .55), leaf=True); emit('grass1_0', grass(2, 46, .95), leaf=True)
    for k in range(5): DETAIL = True; emit(f'house{k}_0', house(k, 0), .010, 1); DETAIL = False; emit(f'house{k}_1', house(k, 0)); emit(f'house{k}_2', house(k, 1))
    emit('pole_0', pole(0)); emit('pole_1', pole(1)); scans(); emit('torii_0', torii(), .02, 2); emit('lantern_0', lantern(), .012, 2); emit('shrine_0', shrine(), .012, 1); emit('mirror_0', mirror()); emit('fan_0', fan()); emit('vending0_0', vending((.85, .86, .88), 0), .02, 2); emit('vending1_0', vending((.75, .05, .05), 1), .02, 2); emit('konbini_0', konbini(), .015, 1); emit('busstop_0', busstop(), .012, 1)
    for n, f, b in (('taxi', taxi, .055), ('van', van, .06), ('keitruck', keitruck, .04), ('boxtruck', boxtruck, .05), ('bus', bus, .07)): emit(n + '_0', f(), b, 3, angle=28); emit(n + '_1', f())
    write(os.path.join(ROOT, 'assets', 'models.nsm'))
    if '--preview' in sys.argv: # contact sheet for eyeballing shapes; colours only hint at the engine's materials
        out = sys.argv[sys.argv.index('--preview') + 1]; want = sys.argv[sys.argv.index('--preview') + 2].split(','); sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'MATERIAL'; sc.display.shading.show_cavity = True; sc.display.shading.show_shadows = True; sc.render.resolution_x, sc.render.resolution_y = 1500, 800
        x = 0; xs = []
        for name, vs, idx, ob in OUT:
            ob.hide_render = name not in want
            if name in want:
                w = max(v[0] for v in vs) - min(v[0] for v in vs); d = max(v[2] for v in vs) - min(v[2] for v in vs); q = 1 if len(want) < 2 else 1; ang = .65; ww = (w * math.cos(ang) + d * math.sin(ang)); ob.matrix_world = Matrix.Translation((x + ww / 2, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Rotation(ang, 4, 'Y'); x += ww * 1.12 + .3; xs.append(max(v[1] for v in vs))
                for mt, (key, col) in zip(ob.data.materials, sorted({(v[8], tuple(v[9:12])) for v in vs})): pass
                mats = sorted({(v[8], tuple(round(c, 4) for c in v[9:12])) for v in vs}); hint = {33: (.04, .05, .07), 34: None, 32: (.75, .12, .08), 29: (1, .8, .5), 13: (.03, .03, .03), 15: (.7, .72, .74), 28: None}
                for mt, (key, col) in zip(ob.data.materials, mats): c = hint.get(key & 255) or col; mt.diffuse_color = (*c, 1)
        cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; cam.type = 'ORTHO'; H = max(xs); cam.ortho_scale = max(x * 1.03, H * 1.25 * 1500 / 800); co.location = (x / 2, -60, H * .5 + 14); co.rotation_euler = (math.radians(77), 0, 0); cam.clip_end = 300; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
