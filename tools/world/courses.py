# Two roads made for driving, laid over the finished network so that no other street moves: the speedway on the south-west coast and the drift road in the north-eastern mountains.
# src/track.cpp knows them by the end of their names. The last lines take the airport's bridge out again: its island is gone.
import numpy as np, math
import biome, net
from net import Road, End, left, tang, at, project, cut, cum, length, tee, crossings
from plan import resample, smooth
near = lambda x: x * x * (3 - 2 * x)
# ------------------------------------------------------------------ the speedway: two bends of different radius, a front straight that bows out towards the stands
MID, GROUND, WIDE, LEVEL, STEEP = np.array([-1090., 2690.]), 7., 9., .06, .50   # its middle, height of the infield, half width of the track, sine of its bank on the straights and in the bends (src/track.cpp works the bank out from the height and LEVEL)
def oval():
    a = np.linspace(0, 2 * math.pi, 181)[:-1]; ring = np.stack([np.cos(a), np.sin(a)], 1); q = np.vstack([ring * 225 + (205, 0), ring * 195 + (-225, 0), [[-30., -238.]]]); o = [int(q[:, 0].argmin())]
    while True:                                   # their hull
        d = q - q[o[-1]]; best = 0
        for i in range(len(q)):
            c = d[best][0] * d[i][1] - d[best][1] * d[i][0]
            if best == o[-1] or c < -1e-9 or abs(c) < 1e-9 and np.hypot(*d[i]) > np.hypot(*d[best]): best = i
        if best == o[0]: break
        o.append(best)
    c, s = math.cos(math.radians(5)), math.sin(math.radians(5)); return resample(smooth(resample(q[o], 4, True), 38, 4, True) @ np.array([[c, -s], [s, c]]) + MID, 4, True)
OVAL = oval()
def bank():                                       # sine of the bank at every point, steep where the track bends
    t = tang(OVAL, True); a = np.unwrap(np.arctan2(t[:, 1], t[:, 0])); k = np.abs(np.roll(a, -1) - np.roll(a, 1)); k = np.where(k > 3, 0, k) / 8; k = LEVEL + (STEEP - LEVEL) * near(np.clip((k * 215 - .12) / .75, 0, 1)); return smooth(np.stack([k, k], 1), 22, 4, True)[:, 0]
BANK = bank()
def beyond(x):                                    # how far points lie outside its line, less than nothing inside, and the nearest point of it
    x = np.atleast_2d(np.asarray(x, float)); d = np.full(len(x), 1e9); n = np.zeros(len(x), int); a, b = OVAL, np.roll(OVAL, -1, 0)
    for i, (p, q) in enumerate(zip(a, b)): e = q - p; t = np.clip((x - p) @ e / (e @ e), 0, 1); w = np.hypot(*(x - p - e * t[:, None]).T); k = w < d; d[k] = w[k]; n[k] = i
    return np.where(biome.inside(OVAL.tolist(), x[:, 0], x[:, 1]), -d, d), n
GATES = [(-1335., 2400.), (-1010., 3000.)]        # where one drives in: before and behind the straights
def speedway(roads, log=print):                   # everything inside its ring street goes; what led there ends on that street
    t = tang(OVAL, True); n = left(t); n *= np.sign(((OVAL - MID) * n).sum(1).mean()); ring = Road('main', 'Shiosai Dori', resample(smooth(resample(OVAL + n * (46 + 40 * near(np.clip(-n[:, 1:], 0, 1))), 4, True), 20, 4, True), 4, True)); ring.loop = True; ring.end = [None, None]; ring.names = {ring.name}; ring.origin = ring.name; poly = ring.p.tolist()
    inner = lambda p: biome.inside(poly, p[:, 0], p[:, 1]); parts = {}; new = []
    for r in list(roads):
        if r.kind not in ('main', 'small') or not inner(r.p).any(): continue
        roads.remove(r); L = length(r); s = [0., *sorted(x[0] for x in crossings(r, ring)), L]; parts[id(r)] = (r, keep := [])
        for i, (a, b) in enumerate(zip(s, s[1:])):
            if b - a < 60 or inner(np.array([at(r, (a + b) / 2)[0]]))[0]: continue
            q = Road(r.kind, r.name, cut(r, a, b)); far = beyond(q.p)[0].max(); q.end = [r.end[0] if i == 0 else End('T', ring), r.end[1] if i == len(s) - 2 else End('T', ring)]
            if far < 120 or sum(E.host is ring for E in q.end if E) == 2 and far < 170: continue
            q.names, q.origin, q.cut = r.names, r.origin, [i > 0, i < len(s) - 2]; keep.append((a, b, q)); new.append(q)
    todo = True
    while todo:                                   # ends that lost their street go to the ring if it is near; pieces left alone are dropped
        todo = False
        for q in list(roads) + new:
            for e, E in enumerate(getattr(q, 'end', None) or ()):
                if not E or E.host is None or id(E.host) not in parts: continue
                x = q.p[-1 if e else 0]; o = [w for _, _, w in parts[id(E.host)][1] if w in new and project(w, x)[0] < 12]
                if o: E.host = o[0]; _, E.s, E.side, _ = project(o[0], q.p[-4 if e else 3]); E.s = project(o[0], x)[1]
                else: q.end[e] = End('dead'); q.lost = True
        for q in list(roads) + new:
            late = lambda E: E and E.t == 'T' and any(E.host is w and (w.cut[0] and E.s < 45 or w.cut[1] and E.s > length(w) - 45) for w in new)   # would join where its street now meets the ring
            if getattr(q, 'lost', False) or any(map(late, q.end or ())): (new if q in new else roads).remove(q); parts[id(q)] = (q, []); todo = True
    roads += new; roads.append(ring)
    for q in new:
        for e in (0, 1):
            if q.cut[e]: tee(q, e)
    m = Road('main', 'Shiosai Speedway', OVAL.copy()); m.loop = True; m.end = [None, None]; m.names = {m.name}; m.origin = m.name; roads.append(m)
    for g in GATES:
        i = int(np.hypot(*(OVAL - g).T).argmin()); c = OVAL[i]; r = Road('main', 'Speedway Gate', resample(np.array([c + n[i] * 140, c + n[i] * (WIDE - .6)]), 4)); X = crossings(r, ring); r.p = cut(r, X[0][0], length(r)); r.end = [End('T', ring), End('T', m, i * length(m) / len(OVAL), 1 if left(t[i]) @ n[i] > 0 else -1)]; r.names = {r.name}; r.origin = r.name; tee(r, 0); roads.append(r)
    log('speedway', round(length(m)), 'm,', len(parts), 'streets gave way,', len(new), 'pieces kept')
def flatten(H, b):                                # the land before any road: level ground for the speedway, autumn woods round the drift road
    a = -3584 + np.arange(len(H)) * 4.; k = np.abs(a - MID[0]) < 800; m = np.abs(a - MID[1]) < 620; X, Z = np.meshgrid(a[k], a[m]); d = beyond(np.stack([X.ravel(), Z.ravel()], 1))[0].reshape(X.shape); w = 1 - near(np.clip((d - 60) / np.where(Z > MID[1], 230, 110), 0, 1)); G = H[np.ix_(m, k)]; H[np.ix_(m, k)] = np.where(G > 0, G * (1 - w) + GROUND * w, G)
    a = -3584 + np.arange(449) * 16.; X, Z = np.meshgrid(a, a); p = touge().p[::6]; b[np.hypot(X[..., None] - p[:, 0], Z[..., None] - p[:, 1]).min(2) < 130] = biome.TRAD; near_ = (np.abs(X - MID[0]) < 620) & (np.abs(Z - MID[1]) < 420); g = np.zeros(X.shape, bool); g[near_] = beyond(np.stack([X[near_], Z[near_]], 1))[0] < 34; b[g] = biome.SUBURB; return H, b   # and grass, not beach, round the speedway
def seat(H, F):                                   # last of all the speedway's bed: along its bank under the track, down a grass slope outside. The land's triangles are 4 m wide: it lies as deep as the bank three metres further in, or one of them would come through the asphalt at the foot
    for f in F:
        if f['name'].endswith(' Speedway'): f['p'][:, 1] = GROUND + WIDE * BANK
    a = -3584 + np.arange(len(H)) * 4.; k = np.abs(a - MID[0]) < 620; m = np.abs(a - MID[1]) < 420; X, Z = np.meshgrid(a[k], a[m]); d, i = beyond(np.stack([X.ravel(), Z.ravel()], 1)); d = d.reshape(X.shape); s = BANK[i].reshape(X.shape); c = np.sqrt(1 - s * s); e = WIDE * c
    y = GROUND + np.where(d < -e, -.12, np.where(d < e + 1.5, np.clip(d - 3 + e, 0, 2 * e) * s / c - .3, np.maximum(-.2, 2 * WIDE * s - .35 - (d - e - 1.5) / 1.8))); G = H[np.ix_(m, k)]; H[np.ix_(m, k)] = np.where(d < 36, y, G); return H
# ------------------------------------------------------------------ the drift road: nine traverses across a steep slope, joined by hairpins, downhill at one steady rate so that a slide never dies
TOP, FALL = (2852., -2112.), .066
PINS = [(268, 18, 0), (14, 17.5, 8), (250, 18, 8), (134, 17, 7), (284, 19, 9), (52, 17.5, 8), (246, 17.5, 8), (104, 18, 7)]   # hairpins from the top: metres from the north edge, radius, how far the traverse before each drifts sideways: neighbours lie close where they join and open out towards the other end
def touge():
    X, Z = TOP; v0, u0 = 0., -30.; out = [np.array([[2646, -2484], [2668, -2486], [2704, -2492], [2738, -2476], [2746, -2440], [2734, -2402], [2746, -2362], [2786, -2330], [2822, -2290], [2846, -2236], [2852, -2180]], float)]
    def leg(ua, va, ub, vb): n = max(6, int(abs(ub - ua) / 4)); q = np.linspace(0, 1, n); u = ua + (ub - ua) * q; return np.stack([X - (va + (vb - va) * q + 5.5 * np.sin((u - 20) * 2 * math.pi / 172) * np.sin(math.pi * q) ** .7), Z + u], 1)   # with the same soft bends in each, so that one slide flows into the next
    for k, (u, r, e) in enumerate(PINS): v1 = v0 + (e if k else 5); a = np.linspace(-math.pi / 2, math.pi / 2, 16)[1:-1]; out += [leg(u0, v0, u, v1), np.stack([X - (v1 + r + r * np.sin(a)), Z + u + (-1 if k % 2 else 1) * r * np.cos(a)], 1)]; u0, v0 = u, v1 + 2 * r
    out += [leg(u0, v0, 316, v0 + 8), np.array([[X - v0 - 14, Z + 352], [2476, -1722], [2456, -1696]], float)]; r = Road('main', 'Tsuzura Touge', resample(smooth(resample(np.vstack(out), 4), 5, 4, False), 4)); r.names = {r.name}; r.origin = r.name; r.top = float(cum(r)[int(np.hypot(*(r.p - np.array([X, Z - 30])).T).argmin())]); return r
def drift(roads, log=print):
    r = touge(); a, b = (min((q for q in roads if q.name == n and q.kind in ('main', 'small')), key=lambda q: project(q, p)[0]) for n, p in (('Lantern Road', r.p[0]), ('Kitsune Pass', r.p[-1])))
    for q in [q for q in roads if q.name.endswith(' Path') and np.hypot(q.p[:, None, 0] - r.p[None, ::3, 0], q.p[:, None, 1] - r.p[None, ::3, 1]).min() < 30]: roads.remove(q); log(q.name, 'gives way')   # a path would cross it
    r.end = [End('T', a), End('T', b)]; tee(r, 0); tee(r, 1); roads.append(r); log('drift road', round(length(r)), 'm')
def bridge(roads):                                # Beach Road, which met itself on the airport's bridge, runs through; the bridge's first stretch still leads down to it
    b = next(r for r in roads if r.name == 'Airport Bridge'); u, v = (next(r for r in roads if r.name == 'Beach Road' and r.end[e].host is b) for e in (1, 0)); u.p = resample(smooth(np.vstack([u.p, v.p]), 9, 4, False), 4); lu = length(u) - length(v); u.end[1] = v.end[1]; roads.remove(v)
    for r in roads:
        for e, E in enumerate(r.end):
            if E and E.host in (u, v) and E.t == 'T': x = r.p[-1 if e else 0]; E.host = u; _, E.s, _, _ = project(u, x); E.side = project(u, r.p[-4 if e else 3])[2]
    b.kind, b.name, b.names, b.origin = 'small', '', set(), ''; b.dead = False; X = crossings(b, u); b.p = cut(b, 0, X[0][0]); b.end[1] = End('T', u); tee(b, 1)
def lay(roads, log=print): bridge(roads); speedway(roads, log); drift(roads, log); return roads
def level(roads, o):                              # both keep heights of their own, whatever the land would like
    for k, r in enumerate(roads):
        s = slice(o['start'][k], o['start'][k + 1]); S = o['S'][s]
        if r.name.endswith(' Speedway'): o['y'][s] = GROUND   # raised onto its bank by seat()
        if r.name.endswith(' Touge'):
            ya, yb = (float(np.interp(E.s, o['S'][h := slice(o['start'][j], o['start'][j + 1])], o['y'][h])) for E in r.end for j, q in enumerate(roads) if q is E.host); L = length(r); y = np.interp(S, [0, 14, r.top, L - 14, L], [ya, ya, yb + FALL * (L - 14 - r.top), yb, yb]); y = smooth(np.stack([y, y], 1), 14, 8, False)[:, 0]; y[0], y[-1] = ya, yb; o['y'][s] = y
    return o
def plain(roads, o, *flags):                      # neither goes over a bridge or through a tunnel
    for k, r in enumerate(roads):
        if r.name.endswith((' Speedway', ' Touge')):
            for f in flags: f[o['start'][k]:o['start'][k + 1]] = False
    return flags
