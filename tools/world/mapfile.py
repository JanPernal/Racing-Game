# Last step of the map compiler: cuts the roads into the land, decides on bridges and tunnels and writes assets/map/map.bin (read by src/world.cpp).
import numpy as np, struct, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import height, biome, courses
from height import *
from net import tang, left
BRIDGE = np.array([6., 6, 7, 9, 4.5, 6, 5, 99]); TUNNEL = np.array([11., 11, 15, 16, 16, 99, 10, 99])
def runs(m, loop):                                # (first, last) of each run of true
    n = len(m)
    if m.all(): return [(0, n - 1)]
    s = int(np.nonzero(~m)[0][0]) if loop else 0; q = np.roll(m, -s); d = np.diff(np.concatenate([[0], q.astype(int), [0]])); return [((a + s), (b - 1 + s)) for a, b in zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0])]
def tidy(m, loop, gap, least, keep=None):         # close short gaps, then drop short runs that need not be kept
    n = len(m); m = m.copy()
    for a, b in runs(~m, loop):
        if b - a + 1 <= gap and (loop or (a > 0 and b < n - 1)): m[np.arange(a, b + 1) % n] = True
    for a, b in runs(m, loop):
        i = np.arange(a, b + 1) % n
        if b - a + 1 < least and not (keep is not None and keep[i].any()): m[i] = False
    return m
def structures(roads, o):                         # bridge and tunnel flags of every node
    K, y, g, zone, st = o['K'], o['y'], o['ground'], o['zone'], o['start']; town = np.isin(zone, (CITY, MODERN)); T = TUNNEL[K]; B = np.where(town & (K != KI['small']) & (K != KI['main']), 2.6, BRIDGE[K]); water = g < SEA_Y + 1; lk = biome.lake(*o['P'].T)
    lv = height.level_of(roads)[o['R']]; e_ = np.minimum(o['S'], np.concatenate([np.full(b - a, o['S'][b - 1]) for a, b in zip(st[:-1], st[1:])]) - o['S']); T = np.where(lv < 0, np.where(e_ > 124, 3.5, 7.7), T); B = np.where(lv > 0, 2.2, B)   # past its ramps a road tunnel in town stays covered: sculpt() piles up what is missing
    free = np.ones(len(y), bool)                  # nothing may join inside a tunnel
    for k, r in enumerate(roads):
        for e in (0, 1):
            E = r.end[e] if not r.loop and getattr(r, 'end', None) else None
            if E and E.host is not None and E.t in ('T', 'merge', 'lead', 'butt'):
                i = st[k + 1] - 1 if e else st[k]; free[max(st[k], i - 6):min(st[k + 1], i + 7)] = False
                for h, q in enumerate(roads):
                    if q is E.host: j = st[h] + int(np.argmin(np.hypot(*(o['P'][st[h]:st[h + 1]] - o['P'][i]).T))); r_ = 16 if E.t == 'merge' else 4; free[max(st[h], j - r_):min(st[h + 1], j + r_ + 1)] = False
    tun = (g - y > T) & free & (K != KI['river']); br = (y - g > B) | ((water | lk) & (K != KI['river'])); must = np.zeros(len(y), bool)
    for k, r in enumerate(roads): s = slice(st[k], st[k + 1]); tun[s] = tidy(tun[s], r.loop, 7, 7) & free[s]
    U, L_ = o['pairs']; deep = tun[L_]; must[U[~deep]] = True; br |= must; br &= ~tun; deepU = tun[U]; 
    for k, r in enumerate(roads):
        s = slice(st[k], st[k + 1]); b = br[s]; mu = must[s]; e = b.copy()
        for d in (-1, 1): q = np.roll(b, d); e |= q if r.loop else np.where(np.arange(len(b)) == (0 if d == 1 else len(b) - 1), False, q)
        br[s] = tidy(e, r.loop, 4, 4, mu) & ~tun[s] & (r.kind != 'river')
    return br, tun
def fine(roads, o, br, tun):                      # everything at 4 m: list of dicts
    out = []; st = o['start']
    for k, r in enumerate(roads):
        s = slice(st[k], st[k + 1]); n = st[k + 1] - st[k]; L = length(r); C = cum(r); m = len(r.p); S_ = C[:m]; so = o['S'][s]; yo = o['y'][s]; near = np.clip(np.round(S_ / L * (n if r.loop else n - 1)).astype(int), 0, n if r.loop else n - 1) % n
        y = np.interp(S_, np.append(so, L), np.append(yo, yo[0])) if r.loop else np.interp(S_, so, yo); y = smooth(np.stack([y, y], 1), 7, 4, r.loop)[:, 0] if m > 9 else y
        out.append(dict(road=r, kind=r.kind, name=r.name, loop=r.loop, p=np.stack([r.p[:, 0], y, r.p[:, 1]], 1), bridge=br[s][near], tunnel=tun[s][near], zone=o['zone'][s][near], s=S_, L=L))
    line = {id(f['road']): f['p'] for f in out}
    for _ in range(2):                            # where the solver left a step between a street and the road it ends on, the street climbs to it
        for f in out:
            for e, E in enumerate(getattr(f['road'], 'end', None) or ()):
                if f['loop'] or not E or E.t != 'T' or id(E.host) not in line: continue
                p, q = f['p'], line[id(E.host)]; x = p[-1 if e else 0]; a, d = q[:-1], np.diff(q, axis=0); t = np.clip(((x[0] - a[:, 0]) * d[:, 0] + (x[2] - a[:, 2]) * d[:, 2]) / np.maximum(d[:, 0] ** 2 + d[:, 2] ** 2, 1e-6), 0, 1); c = a + d * t[:, None]; i = int(np.hypot(c[:, 0] - x[0], c[:, 2] - x[2]).argmin()); up = c[i, 1] - x[1]
                if abs(up) > .25: u = np.clip(1 - (f['L'] - f['s'] if e else f['s']) / min(30 * abs(up) + 16, f['L']), 0, 1); p[:, 1] += up * u * u * (3 - 2 * u)
    return out
def sculpt(H, F, log=print):
    H = H.copy().astype(np.float64); P, T, Y, SL, W_, KK, BR, TU, TOWN, LV = [], [], [], [], [], [], [], [], [], []
    for f in F:
        t = tang(f['p'][:, [0, 2]], f['loop']); y = f['p'][:, 1]; g = np.gradient(y) / 4 if len(y) > 1 else y * 0; P.append(f['p'][:, [0, 2]]); T.append(t); Y.append(y); SL.append(g); W_.append(np.full(len(y), HW[f['kind']] if f['kind'] != 'river' else 7.)); KK.append(np.full(len(y), KI[f['kind']])); BR.append(f['bridge']); TU.append(f['tunnel']); TOWN.append(np.isin(f['zone'], (CITY, MODERN))); LV.append(np.full(len(y), getattr(f['road'], 'level', 0)))
    P, T, Y, SL, W_, KK, BR, TU, TOWN, LV = map(np.concatenate, (P, T, Y, SL, W_, KK, BR, TU, TOWN, LV)); river = KK == KI['river']; open_ = ~BR & ~TU; core = W_ + np.where(river, 2, np.where((KK == KI['main']) | (KK == KI['small']), np.where(TOWN, 4.6, 2.6), 2.4))
    def spread(sel, rad):                        # cells near samples: flat cell index, distance beyond the core, height of the road there
        r = int(rad // CELL) + 1; dz, dx = np.meshgrid(np.arange(-r, r + 1), np.arange(-r, r + 1), indexing='ij'); dz, dx = dz.ravel(), dx.ravel(); k = np.hypot(dx, dz) <= r + .5; dz, dx = dz[k], dx[k]; idx = np.nonzero(sel)[0]
        for a in range(0, len(idx), 6000):
            i = idx[a:a + 6000]; cx = np.round((P[i, 0] + HALF) / CELL).astype(int)[:, None] + dx; cz = np.round((P[i, 1] + HALF) / CELL).astype(int)[:, None] + dz; ok = (cx >= 0) & (cx < N) & (cz >= 0) & (cz < N); ii = np.broadcast_to(i[:, None], cx.shape)[ok]; cx, cz = cx[ok], cz[ok]
            u = cx * CELL - HALF - P[ii, 0]; v = cz * CELL - HALF - P[ii, 1]; al = u * T[ii, 0] + v * T[ii, 1]; la = np.abs(u * T[ii, 1] - v * T[ii, 0]); over = np.maximum(np.abs(al) - 2.9, 0); d = np.where(over > 0, np.hypot(over, np.maximum(la - core[ii], 0)), la - core[ii]); q = d < rad; yield cz[q] * N + cx[q], d[q], (Y[ii] + SL[ii] * np.clip(al, -2.1, 2.1))[q], ii[q], al[q]
    def near(sel, rad): # nearest road for every cell
        D = np.full(N * N, 1e9); V = np.zeros(N * N)
        for c, d, y, i, al in spread(sel, rad): np.minimum.at(D, c, d); k = d <= D[c] + 1e-9; V[c[k]] = y[k]
        return D.reshape(N, N), V.reshape(N, N)
    D, V = near(open_ & (LV == 0), 60); keepc = core; core = W_; edge = near(~TU & ~river, 80)[0]; core = keepc
    for sig in (26, 10, 4):                       # lean the land towards the roads, wide first
        c = D <= 0; w = blur(c.astype(float), sig); H += blur(np.where(c, V - H, 0), sig) / np.maximum(w, 1e-4) * np.clip(w * (3 if sig > 5 else 2.4), 0, 1) * np.where(c, 0, 1); H[c] = V[c]
    D, V = near(open_, 60)                        # the way down into a tunnel or up to a bridge cuts into the land without bending what lies around it
    lo = np.full(N * N, -1e9); hi = np.full(N * N, 1e9)
    for c, d, y, i, al in spread(open_, 44):
        e = np.maximum(d, 0); k = np.where(TOWN[i], .32, .62); rock = np.where(Y[i] > 60, 1.15, .75); np.minimum.at(hi, c, y + np.where(river[i], 40, 1) * 0 + e * rock * np.minimum(1, e / 5 + .25)); np.maximum.at(lo, c, y - e * k * np.minimum(1, e / 5 + .25))
    lo, hi = lo.reshape(N, N), hi.reshape(N, N); clash = lo > hi; H = np.where(clash, V, np.clip(H, lo, hi)); k = D <= 0; H[k] = V[k] - .24
    for c, d, y, i, al in spread(river, 6): h = H.ravel(); np.minimum.at(h, c, y - np.clip(1.3 - (d + 2) * .35, 0, 1.3)); H = h.reshape(N, N)
    for c, d, y, i, al in spread(BR, 4): q = (d < -1) & (D.ravel()[c] > 0); h = H.ravel(); np.minimum.at(h, c[q], y[q] - 1.9); H = h.reshape(N, N)
    deep = TU & np.roll(TU, 1) & np.roll(TU, -1) # the first metres behind a portal stay low, so no slope reaches out over the road
    for c, d, y, i, al in spread(deep, 5): q = D.ravel()[c] > 0; h = H.ravel(); np.maximum.at(h, c[q], y[q] + 7.6 - np.maximum(d[q], 0) * .8); H = h.reshape(N, N)
    return H.astype(np.float32), np.clip(edge, -5, 80)
def expand(F, log=print):                         # two carriageways for motorways, openings in the barriers, ends
    T_ = []; of = {}
    for f in F:
        r = f['road']; f['gaps'] = []
        if f['kind'] in LANE:
            o_, w = LANE[f['kind']]; n = left(tang(f['p'][:, [0, 2]], f['loop'])); of[id(r)] = (len(T_), len(T_) + 1)
            for sg in (1, -1):
                q = f['p'].copy(); q[:, [0, 2]] += n * o_ * sg; z = slice(None, None, sg); T_.append(dict(f, p=q[z], bridge=f['bridge'][z], tunnel=f['tunnel'][z], zone=f['zone'][z], hw=w, oneway=1, gaps=[], twin=len(T_) + (1 if sg > 0 else -1)))
        else: of[id(r)] = (len(T_),) * 2; T_.append(dict(f, hw=2.5 if f['name'].endswith(' Path') else courses.WIDE if f['name'].endswith(' Speedway') else HWK[KI[f['kind']]], oneway=int(f['kind'] in ('ramp', 'ring')), gaps=[], twin=-1))
    for t in T_: q = np.vstack([t['p'], t['p'][:1]]) if t['loop'] else t['p']; t['cum'] = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q[:, [0, 2]], axis=0).T))]); t['ends'] = [(0, -1, 0.)] * 2
    def place(t, x): d = np.hypot(*(t['p'][:, [0, 2]] - x).T); return float(t['cum'][int(d.argmin())])
    CODE = {'T': 1, 'butt': 2, 'merge': 3, 'lead': 4, 'dead': 5, 'stop': 6, 'open': 7}
    for t in T_:
        r = t['road']
        if r.loop or not getattr(r, 'end', None) or t['kind'] == 'river': continue
        for e in (0, 1):
            E = r.end[e]; mine = e if not (t['twin'] >= 0 and T_[t['twin']] is not None and of[id(r)][1] < len(T_) and t is T_[of[id(r)][1]] and t['twin'] >= 0) else 1 - e
            if not E: t['ends'][mine] = (7, -1, 0.); continue
            if E.host is None or id(E.host) not in of: t['ends'][mine] = (CODE[E.t], -1, 0.); continue
            x = r.p[-1 if e else 0]; c = of[id(E.host)]
            if t['kind'] in LANE and E.host.kind in LANE: h = c[0 if (t is T_[of[id(r)][0]]) == (True if E.t != 'butt' else (e == 1) == (E.at == 0)) else 1]
            elif c[0] != c[1]: h = c[0 if (E.s if E.t == 'lead' and False else E.side) > 0 else 1] if E.t == 'merge' else min(c, key=lambda k: np.hypot(*(T_[k]['p'][[0, -1]][:, [0, 2]] - x).T).min())
            else: h = c[0]
            s = place(T_[h], x); t['ends'][mine] = (CODE[E.t], h, s)
            if E.t == 'T': q = r.p[-3 if e else 2] - at(E.host, E.s)[0]; T_[h]['gaps'].append((s, t['hw'] + 6.5, 1 if left(at(E.host, E.s)[1]) @ q < 0 else -1))
            if E.t == 'merge': go = 1 if e == 0 else -1; T_[h]['gaps'].append((s + go * 52, 58., -1))
    return T_
def write(path, H, edge, b16, T_, o, roads, crossings_):
    os.makedirs(os.path.dirname(path), exist_ok=True); f = open(path, 'wb'); f.write(struct.pack('<4sIIff', b'NSM2', N, len(T_), CELL, HALF)); f.write(np.clip(np.round((H + 20) * 128), 0, 65535).astype('<u2').tobytes()); f.write(np.round((edge + 5) * 3).astype(np.uint8).tobytes()); f.write(struct.pack('<I', 449)); f.write(np.where(biome.lake(*np.meshgrid(-HALF + np.arange(449) * 16., -HALF + np.arange(449) * 16.)), 9, b16).astype(np.uint8).tobytes())
    for t in T_:
        nm = t['name'].encode(); f.write(struct.pack('<BBBBfi', KI[t['kind']], int(t['loop']), t['oneway'], len(nm), t['hw'], t['twin'])); f.write(nm); q = t['p']; a = np.zeros(len(q), dtype=[('p', '<f4', 3), ('f', 'u1'), ('z', 'u1'), ('_', '<u2')]); a['p'] = q; a['f'] = t['bridge'] * 1 + t['tunnel'] * 2; a['z'] = t['zone']; f.write(struct.pack('<I', len(q))); f.write(a.tobytes())
        f.write(struct.pack('<I', len(t['gaps']))); [f.write(struct.pack('<ffi', *g)) for g in t['gaps']]; [f.write(struct.pack('<iif', *e)) for e in t['ends']]
    f.write(struct.pack('<I', len(crossings_))); [f.write(struct.pack('<iiffff', *c)) for c in crossings_]; f.close(); return os.path.getsize(path)
def picture(path, H, T_, box=None, b16=None):
    import subprocess; gz, gx = np.gradient(H, CELL); s = np.clip(.62 - (gx * .55 + gz * .55), .12, 1.25)[..., None]; pal = np.array([[205, 190, 225], [232, 205, 200], [240, 215, 170], [240, 228, 160], [150, 200, 130], [105, 150, 105], [190, 165, 120], [225, 228, 235], [110, 160, 210]], float); a = -HALF + np.arange(N) * 4.; q = np.clip(np.round((a + HALF) / 16).astype(int), 0, 448); c = pal[b16[q][:, q]]; im = c * s; im[H < SEA_Y] = (70, 120, 180); X, Z = np.meshgrid(a, a); im[biome.lake(X, Z) & (H < LAKE_Y)] = (80, 140, 200)
    col = {'autobahn': (230, 20, 50), 'highway': (240, 170, 0), 'main': (30, 90, 230), 'small': (40, 40, 40), 'ramp': (0, 140, 100), 'ring': (30, 90, 230), 'rail': (140, 40, 200), 'river': (60, 130, 210)}
    for t in T_:
        p = np.repeat(t['p'], 3, 0); m = np.arange(len(p)); p[1:-1] = (t['p'].repeat(3, 0)[1:-1] + t['p'].repeat(3, 0)[2:]) / 2; i = np.round((p[:, 0] + HALF) / CELL).astype(int); j = np.round((p[:, 2] + HALF) / CELL).astype(int); k = (i > 1) & (i < N - 2) & (j > 1) & (j < N - 2); i, j = i[k], j[k]; cc = np.array(col[t['kind']], float)[None].repeat(len(i), 0); tu = t['tunnel'].repeat(3)[k]; br = t['bridge'].repeat(3)[k]; cc[tu] = cc[tu] * .3 + 178; w = 1 if t['kind'] in ('autobahn', 'highway', 'main') else 0
        for dx in range(-w, w + 1):
            for dz in range(-w, w + 1): im[j + dz, i + dx] = cc
        if br.any(): im[j[br] + w + 1, i[br]] = 255
    if box: i0, j0, i1, j1 = [int((v + HALF) / CELL) for v in box]; im = im[j0:j1, i0:i1]
    im = np.clip(im, 0, 255).astype(np.uint8); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{im.shape[1]}x{im.shape[0]}', '-i', '-', *(['-vf', 'scale=1600:-1:flags=neighbor'] if box else []), path], input=im.tobytes())

if __name__ == '__main__':                        # python3 tools/world/mapfile.py [picture.png] -> assets/map/map.bin, about a minute
    import net, pickle; sys.setrecursionlimit(100000); quiet = lambda *a: None
    H, b, _ = height.land(); R = courses.lay(net.build(region=biome.region, open_=biome.open_, land=biome.land, wild=lambda x, z: int(biome.ids(x, z)) in (biome.NATURE, biome.TRAD, biome.HILLS), ground=lambda q, H=H: bilinear(H, q[:, 0], q[:, 1], 4.))) + height.rivers(); H, b = courses.flatten(H, b)
    for _ in range(2): o = courses.level(R, height.solve(R, H, b, quiet, True)); H = height.lean(H, o, R)
    H = height.ridges(H, o, R); o = courses.level(R, height.solve(R, H, b)); br, tu = courses.plain(R, o, *structures(R, o)); F = fine(R, o, br, tu); h, edge = sculpt(H, F); h = courses.seat(height.peaks(h, b, F), F); T = expand(F)
    lv = [(0, 0, float(p[0]), 0., float(p[1]), 0.) for _, _, p in o['level']]; print('bridges', br.sum() * 8, 'm, tunnels', tu.sum() * 8, 'm,', len(T), 'tracks', round(sum(t['cum'][-1] for t in T) / 1000), 'km,', write(os.path.join(height.biome.__file__.rsplit('/tools', 1)[0], 'assets/map/map.bin'), h, edge, b, T, o, R, lv) >> 20, 'MB')
    if len(sys.argv) > 1: picture(sys.argv[1], h, T, b16=b)
