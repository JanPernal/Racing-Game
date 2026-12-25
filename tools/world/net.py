# Step 2 of the map compiler: junctions, interchanges and local streets. Everything is still flat (x, z).
import numpy as np, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plan import Road, resample, smooth, load, W
RANK = {'autobahn': 5, 'highway': 4, 'rail': 3, 'ring': 2.5, 'main': 2, 'small': 1, 'ramp': 0}
HW = {'autobahn': 14.9, 'highway': 11.0, 'main': 5.0, 'small': 3.3, 'ramp': 3.3, 'ring': 5.0, 'rail': 4.2}   # half width of the whole road; dual ones include the median
LANE = {'autobahn': (8.2, 6.7), 'highway': (6.1, 4.9)}                                                          # carriageway: distance of its middle from the median, half width
RH = 3.3
GRADE = {'main', 'small', 'ring'}
def left(t): return np.stack([t[..., 1], -t[..., 0]], -1)
def tang(p, loop):
    d = np.roll(p, -1, 0) - np.roll(p, 1, 0)
    if not loop: d[0] = p[1] - p[0]; d[-1] = p[-1] - p[-2]
    return d / np.maximum(np.hypot(*d.T), 1e-6)[:, None]
class End:                                        # what the end of a road does: 'T' ends at the side of host; 'butt' continues in host's end `at`; 'merge' runs into a carriageway; 'dead'
    def __init__(s, t, host=None, sh=0., side=0, at=0): s.t, s.host, s.s, s.side, s.at = t, host, sh, side, at
def length(r): q = np.vstack([r.p, r.p[:1]]) if r.loop else r.p; return float(np.hypot(*np.diff(q, axis=0).T).sum())
def cum(r): q = np.vstack([r.p, r.p[:1]]) if r.loop else r.p; return np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))])
def at(r, s, d=0.):                               # point at s, d metres to the LEFT, and direction
    q = np.vstack([r.p, r.p[:1]]) if r.loop else r.p; L = cum(r)
    if r.loop: s = s % L[-1]
    e = 0.
    if not r.loop and (s < 0 or s > L[-1]): e = s if s < 0 else s - L[-1]; s = min(max(s, 0), L[-1])
    i = min(int(np.searchsorted(L, s, 'right')) - 1, len(L) - 2); t = (s - L[i]) / max(L[i + 1] - L[i], 1e-6); T = tang(r.p, r.loop); u = T[i] * (1 - t) + T[(i + 1) % len(T)] * t; u = u / np.hypot(*u)
    return q[i] + (q[i + 1] - q[i]) * t + u * e + left(u) * d, u
def project(r, x):                                # nearest point of r: distance, s, side (+1 = left)
    q = np.vstack([r.p, r.p[:1]]) if r.loop else r.p; a, b = q[:-1], q[1:]; e = b - a; t = np.clip(((x - a) * e).sum(1) / np.maximum((e * e).sum(1), 1e-9), 0, 1); c = a + e * t[:, None]; d = np.hypot(*(x - c).T); i = int(d.argmin())
    L = cum(r); u = e[i] / max(np.hypot(*e[i]), 1e-9); return float(d[i]), float(L[i] + t[i] * (L[i + 1] - L[i])), 1 if (x - c[i]) @ left(u) >= 0 else -1, c[i]
_memo = {}
def crossings(A, B):                              # remembered while neither line changes
    k = (id(A.p), id(B.p)); m = _memo.get(k)
    if m and m[0] is A.p and m[1] is B.p and m[2] == (A.loop, B.loop): return m[3]
    r = _cross(A, B); _memo[k] = (A.p, B.p, (A.loop, B.loop), r); return r
def _cross(A, B):                                 # proper intersections of two polylines: (s on A, s on B, point)
    a = np.vstack([A.p, A.p[:1]]) if A.loop else A.p; b = np.vstack([B.p, B.p[:1]]) if B.loop else B.p
    if (a.max(0) < b.min(0)).any() or (b.max(0) < a.min(0)).any(): return []
    LA, LB = cum(A), cum(B); out = []; K = 16; na, nb = len(a) - 1, len(b) - 1
    ba = [(i, min(i + K, na), a[i:min(i + K, na) + 1].min(0), a[i:min(i + K, na) + 1].max(0)) for i in range(0, na, K)]; bb = [(i, min(i + K, nb), b[i:min(i + K, nb) + 1].min(0), b[i:min(i + K, nb) + 1].max(0)) for i in range(0, nb, K)]
    la, ha = np.array([x[2] for x in ba]), np.array([x[3] for x in ba]); lb, hb = np.array([x[2] for x in bb]), np.array([x[3] for x in bb]); hit = (la[:, None] <= hb[None]).all(2) & (lb[None] <= ha[:, None]).all(2)
    for ia, ib in zip(*np.nonzero(hit)):
            i0, i1 = ba[ia][:2]; j0, j1 = bb[ib][:2]
            P = a[i0:i1, None]; R = a[i0 + 1:i1 + 1, None] - P; Q = b[None, j0:j1]; S = b[None, j0 + 1:j1 + 1] - Q; den = R[..., 0] * S[..., 1] - R[..., 1] * S[..., 0]; den = np.where(abs(den) < 1e-9, 1e-9, den); D = Q - P
            t = (D[..., 0] * S[..., 1] - D[..., 1] * S[..., 0]) / den; u = (D[..., 0] * R[..., 1] - D[..., 1] * R[..., 0]) / den
            for i, j in zip(*np.nonzero((t >= 0) & (t < 1) & (u >= 0) & (u < 1))): out.append((LA[i0 + i] + t[i, j] * (LA[i0 + i + 1] - LA[i0 + i]), LB[j0 + j] + u[i, j] * (LB[j0 + j + 1] - LB[j0 + j]), a[i0 + i] + (a[i0 + i + 1] - a[i0 + i]) * t[i, j]))
    return out
def cut(r, s0, s1):
    L = cum(r); q = np.vstack([r.p, r.p[:1]]) if r.loop else r.p; k = (L > s0 + .5) & (L < s1 - .5); return np.vstack([at(r, s0)[0], q[k], at(r, s1)[0]])
def corners(r, it=60, lim=None):                  # round off corners that are too tight for the kind of road
    lim = lim or {'main': 22, 'small': 13, 'ramp': 38, 'rail': 110}.get(r.kind, 60); p = r.p.copy(); n = len(p)
    if n < 7: return
    for _ in range(it):
        a, b = np.roll(p, 2, 0), np.roll(p, -2, 0); m = (a + b) / 2; sag = np.hypot(*(m - p).T); need = np.clip(sag - (8. * 8.) / (2 * lim), 0, 9)
        if not r.loop: need[:3] = need[-3:] = 0
        if need.max() < .02: break
        w = np.convolve(np.pad(np.minimum(need / np.maximum(sag, 1e-6), 1), 2, 'wrap' if r.loop else 'constant'), np.ones(5) / 5, 'valid')[:, None] * .6
        if not r.loop: w[:2] = w[-2:] = 0
        p = p + (m - p) * w
    r.p = p
# ------------------------------------------------------------------ junctions between ordinary roads
def join(roads):
    live = [r for r in roads if r.kind in GRADE]
    for r in live: r.end = [None, None]
    for r in roads:
        if r.kind not in GRADE: r.end = [None, None]
    P = lambda r, e: r.p[-1 if e else 0]
    ends = [(r, e) for r in live if not r.loop for e in (0, 1)]; used = set(); groups = []
    for i, (r, e) in enumerate(ends):
        if i in used: continue
        g = [i]; used.add(i)
        for j in range(i + 1, len(ends)):
            if j not in used and np.hypot(*(P(r, e) - P(*ends[j]))) < 32: g.append(j); used.add(j)
        groups.append([ends[k] for k in g])
    alias = {}
    def res(r):
        while r in alias: r = alias[r]
        return r
    todo = []
    for g in groups:
        g = [x for x in g]; c = np.mean([P(r, e) for r, e in g], 0)
        body = [(project(o, c)[0], o) for o in live if o not in [x[0] for x in g]]; body = min(body, key=lambda x: x[0], default=(1e9, None))
        if len(g) >= 2 and body[0] > 40:
            dirs = [(P(r, e) - (r.p[-1 - min(8, len(r.p) - 1)] if e else r.p[min(8, len(r.p) - 1)])) for r, e in g]; dirs = [d / np.hypot(*d) for d in dirs]
            same = [(i, j) for i in range(len(g)) for j in range(i) if g[i][0].kind == g[j][0].kind] or [(i, j) for i in range(len(g)) for j in range(i)]
            best = min(((dirs[i] @ dirs[j]) - .25 * (g[i][0].kind == g[j][0].kind == 'main') + (0 if g[i][0].kind == g[j][0].kind else (.6 if len(g) > 2 else 0)), i, j) for i, j in same)
            todo.append((c, g[best[1]], g[best[2]], [x for k, x in enumerate(g) if k not in best[1:]]))
        else: todo.append((c, body[1] if len(g) > 1 and body[0] < 75 else None, None, g))
    tees = []
    for c, a, b, rest in todo:                    # two ends that continue each other become one road (or meet end to end when the kind differs)
        if a and not b:
            for x in rest: tees.append(('T', c, x, a))
            continue
        if a:
            (ra, ea), (rb, eb) = a, b; ra0, rb0 = ra, rb
            if ra.kind != rb.kind: ra.end[ea] = End('butt', rb, at=eb); rb.end[eb] = End('butt', ra, at=ea); (ra.p.__setitem__(-1 if ea else 0, c)); (rb.p.__setitem__(-1 if eb else 0, c))
            else: tees.append(('join', c, a, b))
        for x in rest: tees.append(('T', c, x, None))
    owner = {id(r): r for r in live}; where = {(id(r), e): (r, e) for r in live for e in (0, 1)}
    for t, c, a, b in [x for x in tees if x[0] == 'join']:
        (ra, ea), (rb, eb) = where[id(a[0]), a[1]], where[id(b[0]), b[1]]
        if ra is rb: ra.p = np.vstack([ra.p[:-1]]); ra.loop = True; ra.end = [None, None]; ra.p = resample(ra.p, 4, True); continue
        pa = ra.p if ea else ra.p[::-1]; pb = rb.p if not eb else rb.p[::-1]; ra.p = np.vstack([pa[:-1], c[None], pb[1:]])
        if rb.kind == 'main': ra.kind = 'main'
        ne = [ra.end[1 - ea], rb.end[1 - eb]]; keep = {k: v for k, v in where.items()}
        for k, (r, e) in keep.items():
            if r is ra: where[k] = (ra, 0) if e == 1 - ea else (ra, 9)
            elif r is rb: where[k] = (ra, 1) if e == 1 - eb else (ra, 9)
        ra.end = ne; ra.names |= rb.names; roads.remove(rb); live.remove(rb)
        for i, n in enumerate(ne):
            if n and n.t == 'butt': n.host.end[n.at] = End('butt', ra, at=i)
    for t, c, a, b in [x for x in tees if x[0] == 'T']:
        r, e = where[id(a[0]), a[1]]
        if e == 9: continue
        p = r.p[-1 if e else 0]; cand = [(0, 0, b)] if b and b in live and b is not r else sorted(((project(o, p)[0] + 40 * (not o.loop and min(np.hypot(*(o.p[k] - p)) for k in (0, -1)) < 25), id(o), o) for o in live if o is not r))[:1]  # rather a road that passes than one that ends here too
        if r.dead and e == 1 or not cand or cand[0][0] > 75: r.end[e] = End('dead'); continue
        r.end[e] = End('T', cand[0][2])
    return roads
def tee(r, e):                                    # bring the end of r square onto the side of its host
    E = r.end[e]; h = E.host; p = r.p if e else r.p[::-1]; X = crossings(Road(r.kind, '', p), h); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); tail = [x for x in X if x[0] > L[-1] - 90]; reach = HW[h.kind] + 34
    end = tail[0][0] if tail else L[-1]; k = np.nonzero((L <= end) & (np.hypot(*(p - (tail[0][2] if tail else p[-1])).T) > (reach if tail else 14)))[0]; b = p[k[-1]] if len(k) else p[0]; i = k[-1] if len(k) else 0
    v = b - p[max(0, i - 5)]; v = v / np.hypot(*v) if np.hypot(*v) > 1 else (p[-1] - b) / max(np.hypot(*(p[-1] - b)), 1e-6); c = [x for x in crossings(Road('x', '', np.array([b, b + v * 110])), h)]; d, s, _, near = project(h, b)
    if c and c[0][0] < d * 1.5 + 8: s, near = c[0][1], c[0][2]
    if d < reach - 12:                            # too close already: step back
        k = np.nonzero(np.array([project(h, q)[0] for q in p[max(0, i - 12):i + 1]]) > reach - 8)[0]; i = max(0, i - 12) + k[-1] if len(k) else max(0, i - 12); b = p[i]
    _, u = at(h, s); side = 1 if (b - near) @ left(u) >= 0 else -1; taken = [o.s for q in TEES.get(id(h), []) for o in [q] if o is not E and o.side == side and o.host is h]; TEES.setdefault(id(h), []).append(E)
    for _ in range(3):                            # leave room to a neighbour that already joins here
        for o in taken:
            if abs(s - o) < 30: s = o + 30 * (1 if s >= o else -1)
    if not h.loop: s = min(max(s, 14), length(h) - 14)
    c, u = at(h, s); n = left(u) * side; e0 = HW[h.kind]; q = [c + n * (e0 + 15), c + n * (e0 + 7), c + n * (e0 - .5)]; p = p[:i + 1]; m = np.hypot(*(q[0] - b)); v = p[-1] - p[max(0, i - 4)] if i else q[0] - b; v = v / max(np.hypot(*v), 1e-6)
    mid = [(1 - t) ** 3 * b + 3 * (1 - t) ** 2 * t * (b + v * m * .4) + 3 * (1 - t) * t * t * (q[0] + n * m * .4) + t ** 3 * q[0] for t in np.linspace(0, 1, int(m / 3) + 2)[1:-1]]
    p = resample(np.vstack([p, *[x[None] for x in mid], *[x[None] for x in q]]), 4); r.p = p if e else p[::-1].copy(); E.s = s; E.side = side; corners(r)
TEES = {}
def split_crossings(roads):                       # at-grade crossings: the larger road runs through, the other one ends on both sides of it
    todo = True; done = 0
    while todo:
        todo = False; G = [r for r in roads if r.kind in GRADE]
        for i, a in enumerate(G):
            for b in G[:i]:
                for sa, sb, c in crossings(a, b):
                    la, lb = length(a), length(b); ea = not a.loop and (sa < 9 and a.end[0] and a.end[0].host is b or sa > la - 9 and a.end[1] and a.end[1].host is b); eb = not b.loop and (sb < 9 and b.end[0] and b.end[0].host is a or sb > lb - 9 and b.end[1] and b.end[1].host is a)
                    if ea or eb: continue
                    h, r, s = (a, b, sb) if (RANK[a.kind], la) > (RANK[b.kind], lb) else (b, a, sa)
                    if r.loop:
                        L = length(r); q = np.vstack([cut(r, s, L)[:-1], cut(r, 0, s)]) if 4 < s < L - 4 else np.vstack([r.p, r.p[:1]]); r.p = resample(q, 4); r.loop = False; r.end = [End('T', h), End('T', h)]; tee(r, 0); tee(r, 1); todo = True; break
                    L = length(r); parts = [(cut(r, 0, s), r.end[0], End('T', h)), (cut(r, s, L), End('T', h), r.end[1])]; roads.remove(r); new = []
                    for q, e0, e1 in parts:
                        n = Road(r.kind, r.name, q); n.end = [e0, e1]; n.names = r.names; n.origin = r.origin
                        if len(q) * 4 < 40 or length(n) < 34:  # a stub: drop it
                            for z in (e0, e1):
                                if z and z.t == 'butt': z.host.end[z.at] = End('dead')
                            new.append(None); continue
                        new.append(n); roads.append(n)
                    for o in roads:                # things that ended on the old road now end on the right half
                        for E in getattr(o, 'end', []):
                            if E and E.host is r:
                                if E.t == 'butt': n = new[0 if E.at == 0 else 1]; E.host = n if n else E.host
                                else:
                                    k = 0 if E.s < s else 1; n = new[k] or new[1 - k]
                                    if n: E.host = n; E.s = project(n, o.p[0 if o.end[0] is E else -1])[1]
                    for k, n in enumerate(new):
                        if n: tee(n, 1 - k)
                    done += 1; todo = True; break
                if todo: break
            if todo: break
    return done
# ------------------------------------------------------------------ interchanges
def hermite(pts, step=4):                         # smooth curve through points (Catmull-Rom, centripetal enough at this spacing)
    p = np.asarray(pts, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]; t0 = 0; t1 = max(np.hypot(*(b - a)), 1e-3) ** .5; t2 = t1 + max(np.hypot(*(c - b)), 1e-3) ** .5; t3 = t2 + max(np.hypot(*(d - c)), 1e-3) ** .5
        for t in np.linspace(t1, t2, 14)[:-1]: A1 = a * (t1 - t) / (t1 - t0) + b * (t - t0) / (t1 - t0); A2 = b * (t2 - t) / (t2 - t1) + c * (t - t1) / (t2 - t1); A3 = c * (t3 - t) / (t3 - t2) + d * (t - t2) / (t3 - t2); B1 = A1 * (t2 - t) / (t2 - t0) + A2 * (t - t0) / (t2 - t0); B2 = A2 * (t3 - t) / (t3 - t1) + A3 * (t - t1) / (t3 - t1); o.append(B1 * (t2 - t) / (t2 - t1) + B2 * (t - t1) / (t2 - t1))
    o.append(p[-1]); return resample(np.array(o), step)
def taper(h, s, way, go):                         # points of a ramp along the outer edge of a carriageway of h; way = +1/-1 direction of travel; go = +1 leaving at s, -1 arriving at s
    off, hw = LANE[h.kind]; i = off + hw - RH; o = off + hw + RH + .4; L = lambda a, d: at(h, s + way * a, way * d)[0]
    return [L(0, i), L(18, i), L(36, i + .15 * (o - i)), L(60, i + .55 * (o - i)), L(84, o), L(104, o + 1.6)] if go > 0 else [L(-104, o + 1.6), L(-84, o), L(-60, i + .55 * (o - i)), L(-36, i + .15 * (o - i)), L(-18, i), L(0, i)]
def ramp(name, a, mid, b, ends):
    r = Road('ramp', name, hermite(list(a) + [np.asarray(m, float) for m in mid] + list(b))); r.end = ends; corners(r, 80); return r
def frame(h, sh, g, sg, X):                       # curved coordinates around a crossing: a metres along h, b metres along g
    return lambda a, b: at(h, sh + a)[0] + at(g, sg + b)[0] - X
def clover(h, sh, g, sg, X, name, R=44):
    out = []; oh, wh = LANE[h.kind]; og, wg = LANE[g.kind]; F = frame(h, sh, g, sg, X); uh, ug = at(h, sh)[1], at(g, sg)[1]
    for (A, sA, oA, wA), (B, sB, oB, wB), sw in (((h, sh, oh, wh), (g, sg, og, wg), 0), ((g, sg, og, wg), (h, sh, oh, wh), 1)):
        uA, uB = at(A, sA)[1], at(B, sB)[1]; G = (lambda a, b: F(a, b)) if not sw else (lambda a, b: F(b, a))
        for w in (1, -1):                         # travelling along A in direction w
            l = 1 if left(uA * w) @ uB > 0 else -1; T = lambda a, b: G(w * a, l * b)   # b grows to the left of travel
            # outer ramp: turn left before the bridge, onto B in direction l
            e = oB + wB + 2 * R + 30; f = oA + wA + 2 * R + 30
            out.append(ramp(name, taper(A, sA - w * 300, w, 1), [T(-e * .92, oA + wA + 26), T(-e * .66, f * .66), T(-(oB + wB + 26), f * .92)], taper(B, sB + l * 300, l, -1), [End('merge', A, sA - w * 300, w), End('merge', B, sB + l * 300, l)]))
            # loop: pass the bridge, turn left through 270 degrees, onto B in direction -l
            cy = oA + wA + RH + 3 + R; cx = oB + wB + RH + 3 + R; c = [T(cx + R * math.sin(q), cy - R * math.cos(q)) for q in np.radians([30, 65, 100, 135, 170, 205, 240])]
            out.append(ramp(name, taper(A, sA + w * (cx - 104), w, 1)[:5], c, taper(B, sB + l * (cy - 104), -l, -1)[1:], [End('merge', A, sA + w * (cx - 104), w), End('merge', B, sB + l * (cy - 104), -l)]))
    return out
def trumpet(h, sh, g, eg, name, R=46):            # dual road g ends (end eg) on dual road h
    X, uh = at(h, sh); Lg = length(g); p = g.p if eg else g.p[::-1]; L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); c = [x for x in crossings(Road('x', '', p), h) if L[-1] - 80 < x[0] < L[-1] - 1]; sx = c[-1][0] if c else L[-1]; k = L < sx - 150; stop = int(k.sum()); G0 = Road('x', '', p[:stop]); d = (X - p[stop - 1]); d /= np.hypot(*d)
    g.p = p[:stop] if eg else p[:stop][::-1].copy(); og, wg = LANE[g.kind]; oh, wh = LANE[h.kind]; D = float(np.hypot(*(X - p[stop - 1])))
    v = d; w = 1 if left(v) @ uh < 0 else -1      # w: direction along h that lies to the right of someone arriving on g
    F = lambda a, b: at(h, sh + w * a)[0] + v * b  # a to the right, b beyond h
    Lg = length(g); sg = lambda back: (Lg - back) if eg else back; wayin = 1 if eg else -1
    I = lambda back, o: at(g, sg(back), wayin * o)[0] # o metres left of travel towards h
    cy = oh + wh + RH + 4 + R; cx = R + 5.5; out = []
    out.append(ramp(name, [I(0.1, og), F(-og, -D * .6), F(-5.5, -D * .3), F(-5.5, 0)], [F(-5.5, cy * .75), F(4, cy + R * .75), F(cx * .7, cy + R + 13), F(cx + R * .75, cy + R * .72 + 10), F(cx + R + 32, cy * .72)], taper(h, sh + w * (cx + R + 215), w, -1), [End('lead', g, eg, wayin), End('merge', h, sh + w * (cx + R + 215), w)]))
    c = [F(cx + R * math.sin(q), cy - R * math.cos(q)) for q in np.radians([30, 65, 100, 135, 170, 205, 240, 262])]
    out.append(ramp(name, taper(h, sh + w * (cx - 104), w, 1)[:5], c, [F(5.5, 10), F(5.5, -D * .3), F(og, -D * .6), I(0.1, -og)], [End('merge', h, sh + w * (cx - 104), w), End('lead', g, eg, -wayin)]))
    out.append(ramp(name, taper(g, sg(150), wayin, 1), [F(-34, -D * .52), F(-88, -(oh + wh + 26))], taper(h, sh - w * 270, -w, -1), [End('merge', g, sg(150), wayin), End('merge', h, sh - w * 270, -w)]))
    out.append(ramp(name, taper(h, sh + w * 270, -w, 1), [F(88, -(oh + wh + 26)), F(34, -D * .52)], taper(g, sg(150), -wayin, -1), [End('merge', h, sh + w * 270, -w), End('merge', g, sg(150), -wayin)]))
    g.end[eg] = End('open'); return out
def diamond(h, sh, m, sm, X, name, J=92, ends=(True, True)):
    out = []; uh = at(h, sh)[1]; um = at(m, sm)[1]; o, w = LANE[h.kind]; F = frame(h, sh, m, sm, X)
    for l in (1, -1):                             # the carriageway on the side of m's direction l
        way = 1 if left(uh) @ (um * l) > 0 else -1; Lm = length(m)
        if not 12 < sm + l * J < Lm - 12: continue
        T = lambda a, b: F(way * a, l * b); q, um2 = at(m, sm + l * J); n = left(um2); e = HW[m.kind]
        for go in (1, -1):                        # go=1: leaves the motorway before m; -1: joins it after m
            side = 1 if (at(h, sh - way * go * 60)[0] - X) @ n > 0 else -1; foot = [q + n * side * (e + 26), q + n * side * (e + 14), q + n * side * (e + 6), q + n * side * (e - .5)]; mid = [T(-go * 108, o + w + 17), T(-go * 66, (o + w + 17) * .45 + J * .55)]
            if go > 0: out.append(ramp(name, taper(h, sh - way * 262, way, 1), mid, foot, [End('merge', h, sh - way * 262, way), End('T', m, sm + l * J, side)]))
            else: out.append(ramp(name, foot[::-1], mid[::-1], taper(h, sh + way * 262, way, -1), [End('T', m, sm + l * J, side), End('merge', h, sh + way * 262, way)]))
    return out
# ------------------------------------------------------------------ local streets
def shoot(roads, region, seed=5):
    """Fills built-up areas with side streets: rays leave a road square to it and stop at the next one.
    region(x, z) -> (distance between streets, smallest block depth) or None."""
    rng = np.random.default_rng(seed); K = 32.; new = []
    solid = {}                                    # samples of everything by cell: position, half width, kind, road
    def put(r):
        q = resample(r.p, 4, r.loop); 
        for x in q: solid.setdefault((int(x[0] // K), int(x[1] // K)), []).append((x[0], x[1], HW[r.kind], r.kind, r))
    for r in roads: put(r)
    def close(x, rad):
        n = int(rad // K) + 1; cx, cz = int(x[0] // K), int(x[1] // K); return [q for i in range(cx - n, cx + n + 1) for j in range(cz - n, cz + n + 1) for q in solid.get((i, j), ()) if (q[0] - x[0]) ** 2 + (q[1] - x[1]) ** 2 < rad * rad]
    front = [r for r in roads if r.kind in ('main', 'small')]
    for gen in range(3):
        born = []
        for r in front:
            L = length(r); s = 45 + 30 * rng.random()
            while s < L - 40:
                x, u = at(r, s); g = region(*x); step = 28.
                if g:
                    gap, depth = g
                    for side in (1, -1):
                        n = left(u) * side; a = x + n * (HW[r.kind] + 3)
                        if any(E.host is r and abs(E.s - s) < gap * .72 and E.side == side for q in roads + new for E in q.end if E and E.t == 'T'): continue
                        if any(E.host is r and 1 < abs(E.s - s) < 32 for q in roads + new for E in q.end if E and E.t == 'T'): continue
                        bend = (rng.random() - .5) * .0016; d = n.copy(); y = a.copy(); pts = [x + n * (HW[r.kind] - .5), a]; hit = None
                        for k in range(int(620 / 6)):
                            d = d + left(d) * bend * 6; d /= np.hypot(*d); y = y + d * 6; pts.append(y.copy()); c = close(y, 46); far = k * 6 + 6
                            if not region(*y): bad = True; break
                            bad = False; beside = False
                            for q in c:
                                if q[4] is r and far < 60: continue
                                w = math.hypot(q[0] - y[0], q[1] - y[1])
                                if q[3] in ('main', 'small') and w < q[2] + 5: hit = q; break
                                if q[3] not in ('main', 'small') and w < q[2] + 16: bad = True; break
                            if hit or bad: break
                            if any(q[3] in ('main', 'small') and q[4] is not r and abs((np.array([q[0], q[1]]) - y) @ left(d)) > 20 and abs((np.array([q[0], q[1]]) - y) @ d) < 8 for q in c) and far > 40: beside = True; break   # would run beside another street
                        if hit is None and not beside and gen < 2 and len(pts) * 6 > 130:   # a motorway or the edge of town: end in a turning circle, others may join it
                            z = Road('small', '', resample(np.array(pts[:-7]), 4)); z.names = set(); z.origin = ''; z.end = [End('T', r, s, side), End('dead')]; TEES.setdefault(id(r), []).append(z.end[0]); new.append(z); born.append(z); put(z); continue
                        if hit is None or hit[4] is r or len(pts) * 6 < depth: continue
                        h = hit[4]; X = [c for c in crossings(Road('x', '', np.vstack([pts[1:], [y + d * 14]])), h)]
                        if not X: continue
                        _, uh = at(h, X[0][1]); 
                        if abs(d @ uh) > .62 or (not h.loop and not 26 < X[0][1] < length(h) - 26): continue
                        if any(E.host is h and 1 < abs(E.s - X[0][1]) < 32 for q in roads + new for E in q.end if E and E.t == 'T'): continue
                        z = Road('small', '', resample(np.vstack([pts[:-1], X[0][2][None]]), 4)); z.names = set(); z.origin = ''; z.end = [End('T', r, s, side), End('T', h)]; tee(z, 1)
                        if length(z) < depth * .8: TEES[id(h)].pop(); continue
                        TEES.setdefault(id(r), []).append(z.end[0]); new.append(z); born.append(z); put(z)
                s += step
        front = born
    return new
def connect(roads, open_, ground, log=print, land=None, wild=None):
    """Leads streets that end blind on into the network: in a bend into another blind street, or square onto the side of a road nearby.
    open_(x, z): may a street run here; ground(points): height of the land."""
    wanted = {r.name for r in roads if getattr(r, 'dead', False)}; late = {r.name for r in roads if getattr(r, 'late', False)}; turned = [r for r in roads if r.kind == 'main' and not r.loop and r.origin not in wanted and r.end[0] and r.end[0].t == 'dead' and r.end[1] and r.end[1].t != 'dead']
    def flip(r): r.p = r.p[::-1].copy(); r.end = r.end[::-1]; moved(r, r)
    def moved(old, new):                          # what ended on the old line now ends on the new one
        for q in roads:
            for i, E in enumerate(q.end):
                if E and E.t == 'T' and E.host is old: _, E.s, E.side, _ = project(new, q.p[-1 if i else 0]); E.host = new
        TEES[id(new)] = TEES.get(id(new), []) + TEES.pop(id(old), []) if old is not new else TEES.get(id(new), [])
    for r in turned: flip(r)                      # worked on from their blind end
    blind = [r for r in roads if r.kind in ('main', 'small') and not r.loop and r.origin not in wanted | late and r.end[1] and r.end[1].t == 'dead']; total = len(blind); done = [0, 0]
    line = {}                                     # per road: samples every 4 m, direction, distance along it
    def put(r): q = resample(r.p, 4, r.loop); line[id(r)] = (r, q, tang(q, r.loop), np.arange(len(q)) * length(r) / max(len(q) - (0 if r.loop else 1), 1))
    for r in roads: put(r)
    def bend(b, v, c, n, k): m = np.hypot(*(c - b)) * k; t = np.linspace(0, 1, 60)[:, None]; return (1 - t) ** 3 * b + 3 * (1 - t) ** 2 * t * (b + v * m) + 3 * (1 - t) * t * t * (c + n * m) + t ** 3 * c   # leaves b along v, arrives at c against n
    def radius(q): e = np.diff(q, axis=0); a, b = e[:-1], e[1:]; return (np.hypot(*b.T) / np.maximum(np.abs(np.arctan2(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], (a * b).sum(1))), 1e-6)).min()   # of the fine curve, so short bends count too
    def clear(q, r, keep, other, tail, S):        # nothing else in the way; its own road may touch the first metres, the one it goes to the last
        for o, P_, L in S:
            hit = np.hypot(q[:, None, 0] - P_[None, :, 0], q[:, None, 1] - P_[None, :, 1]) < HW[o.kind] + (13 if o.kind in GRADE else 16)
            if o is r: hit &= (L < keep - 45)[None]
            if o is other: hit[-14:] = False
            if o is other and tail is not None: hit &= (L < tail - 45)[None]
            if hit.any(): return False
        g = ground(q); return all(open_(*x) for x in q[::3]) and (len(q) < 7 or np.abs(g[6:] - g[:-6]).max() < 24 * (.12 if r.kind == 'main' else .17))
    def last(r): return max([E.s for q in roads for E in q.end if E and E.t == 'T' and E.host is r], default=0) + 26  # a street keeps the part that others join
    def best(r):
        L = length(r); e = r.p[-1]; main = r.kind == 'main'; reach = 420 if main else 290; S = [(o, q[k], l[k]) for o, q, _, l in line.values() for k in [np.hypot(*(q - e).T) < reach + 130] if k.any()]; tee_s = {}
        for q in roads:
            for E in q.end:
                if E and E.t == 'T' and E.host is not None: tee_s.setdefault(id(E.host), []).append(E.s)
        starts = [(back, *at(r, L - back)) for back in (0, 20, 40, 60, 85, 110) if L - back > max(last(r), 40)] or [(0, *at(r, L))]; todo = []
        turn = lambda a, b: math.acos(max(-1, min(1, float(a @ b))))
        for o in blind:
            if o is r or o.origin or r.origin or o.end[0].host is r or r.end[0].host is o: continue   # nor may a street end on itself
            M = length(o)
            if np.hypot(*(o.p[-1] - e)) > 330: continue
            for back, b, v in starts:
                for b2 in (0, 20, 40, 60, 85, 110):
                    if b2 and M - b2 < max(last(o), 40): break
                    c, w = at(o, M - b2); d = np.hypot(*(c - b))
                    if 24 < d < 330: x = (c - b) / d; todo.append((d + 45 * (turn(v, x) + turn(x, -w)) + .3 * (back + b2) - 30, back, b, v, o, c, w, M - b2, 0.))
        for o, q, t, l in list(line.values()):
            if o.kind not in ('main', 'small') or o is r: continue
            M = length(o); k = np.nonzero((np.hypot(*(q - e).T) < reach) & ((l > 30) & (l < M - 30) | o.loop))[0][::2]
            for i in k:
                s = l[i]
                if any(1 < abs(s - x) < 34 for x in tee_s.get(id(o), ())): continue
                side = 1 if (e - q[i]) @ left(t[i]) >= 0 else -1; n = left(t[i]) * side; c = q[i] + n * (HW[o.kind] + 15)
                for back, b, v in starts:
                    d = np.hypot(*(c - b))
                    if d > 18: x = (c - b) / d; todo.append((d + 45 * (turn(v, x) + turn(x, -n)) + .3 * back, back, b, v, o, c, n, None, s))
        todo.sort(key=lambda x: x[0])
        for cost, back, b, v, o, c, n, tail, s in todo[:700]:
            if cost > (680 if main else 520): break
            for k in (.4, .55, .7):
                q = bend(b, v, c, n, k)
                if radius(q) < (26 if main else 15): continue
                q = resample(q, 4)
                if tail is None: q = np.vstack([q, c - n * 8, c - n * 15.5])
                if clear(q, r, L - back, o, tail, S): return cost, back, q, o, tail, s
        return None
    plan = {id(r): best(r) for r in blind}
    while True:
        r = min((r for r in blind if plan[id(r)]), key=lambda r: (r.kind != 'main', plan[id(r)][0]), default=None)   # main roads choose first
        if r is None: break
        now = best(r)                             # the others may have changed since
        if now is None or now[0] > plan[id(r)][0] + 1: plan[id(r)] = now; continue
        _, back, q, o, tail, s = now; p = cut(r, 0, length(r) - back); blind.remove(r)
        if tail is None: r.p = resample(np.vstack([p[:-1], q]), 4); r.end[1] = End('T', o, project(o, q[-1])[1], project(o, q[-2])[2]); TEES.setdefault(id(o), []).append(r.end[1]); done[1] += 1
        else:
            r.p = resample(np.vstack([p[:-1], q[:-1], cut(o, 0, tail)[::-1]]), 4); r.end[1] = o.end[0]; blind.remove(o); roads[:] = [x for x in roads if x is not o]; line.pop(id(o)); moved(o, r); done[0] += 1
        moved(r, r); put(r)
    log('blind streets:', total, 'of them', 2 * done[0], 'joined in pairs,', done[1], 'led to a road,', len(blind), 'left')
    # What is left stands on steep or crowded ground: a road that may wind looks for its own way down, on a grid of places and directions.
    G_, D_ = 10., 16; dirs = np.stack([np.cos(np.arange(D_) * 2 * math.pi / D_), np.sin(np.arange(D_) * 2 * math.pi / D_)], 1)
    def wind(r, steep, reach):
        L = length(r); e = r.p[-1]; n = int(reach / G_); m = 2 * n + 1; ax = (np.arange(m) - n) * G_; X, Z = np.meshgrid(ax + e[0], ax + e[1]); cell = np.stack([X.ravel(), Z.ravel()], 1); H = ground(cell); free = np.array([bool(land(*c)) for c in cell]); goal = {}
        for o, q, t, l in line.values():
            k = np.hypot(*(q - e).T) < reach * 1.5
            if o is r: k &= l < L - 60
            if not k.any(): continue
            lim = HW[o.kind] + (13 if o.kind in GRADE else 16)
            for a in range(0, len(cell), 4000): free[a:a + 4000] &= (np.hypot(cell[a:a + 4000, None, 0] - q[k][None, :, 0], cell[a:a + 4000, None, 1] - q[k][None, :, 1]) > lim).all(1)
            if o is r or o.kind not in ('main', 'small') or o.host_ is r: continue
            M = length(o); busy = [E.s for x in roads for E in x.end if E and E.t == 'T' and E.host is o]
            for i in np.nonzero(k & (((l > 34) & (l < M - 34)) | o.loop))[0][::2]:
                if any(abs(l[i] - x) < 34 for x in busy) or np.hypot(*(q[i] - e)) < getattr(r, 'least', 0): continue
                for sd in (1, -1):
                    nn = left(t[i]) * sd; c = q[i] + nn * (HW[o.kind] + 24); u, v = int(round((c[0] - e[0]) / G_)) + n, int(round((c[1] - e[1]) / G_)) + n
                    if 0 <= u < m and 0 <= v < m: goal.setdefault(v * m + u, []).append((o, l[i], q[i], nn))
        import heapq; best_, prev_, heap = {}, {}, []
        for back in (0, 20, 40, 60, 85, 110, 150, 200):
            if back and L - back < max(last(r), 40): break
            b, v = at(r, L - back); u, w = int(round((b[0] - e[0]) / G_)) + n, int(round((b[1] - e[1]) / G_)) + n; s = ((w * m + u), int(round(math.atan2(v[1], v[0]) / (2 * math.pi / D_))) % D_); c = .4 * back
            if c < best_.get(s, 1e9): best_[s] = c; prev_[s] = back; heapq.heappush(heap, (c, s))
        hop = [[(int(round(dirs[k][0] * f)), int(round(dirs[k][1] * f))) for k in range(D_)] for f in (2.24,)][0]
        while heap:
            c, s = heapq.heappop(heap)
            if c > best_[s]: continue
            i, k = s; u, w = i % m, i // m
            for o, l_, q0, nn in goal.get(i, ()):
                if -(dirs[k] @ nn) < .8: continue
                p, x = [], s
                while isinstance(prev_[x], tuple): p.append(cell[x[0]]); x = prev_[x]
                back = prev_[x]; b, v = at(r, L - back); p = [q0 + nn * a for a in (HW[o.kind], HW[o.kind] + 8, HW[o.kind] + 16)] + p; q = resample(np.array([b] + [b + v * 8] + p[::-1]), 4)
                if len(q) < 8: continue
                f = smooth(q, 9, 4, False); f = np.vstack([f[:-4], q[-4:]]) if len(q) > 12 else q; f = resample(f, 4)
                w_ = np.vstack([cut(r, 0, L - back)[:-1], f]); z = resample(w_, 8); far = np.hypot(z[:, None, 0] - z[None, :, 0], z[:, None, 1] - z[None, :, 1]) + 1e3 * (np.abs(np.arange(len(z))[:, None] - np.arange(len(z))[None]) < 7)   # nor may it cross itself
                if radius(f) > 9 and far.min() > 22: return c, back, f, o, l_
            for dk in (0, 1, -1):
                k2 = (k + dk) % D_; u2, w2 = u + hop[k2][0], w + hop[k2][1]
                if not (0 <= u2 < m and 0 <= w2 < m): continue
                j = w2 * m + u2
                if not free[j]: continue
                d = math.hypot(*hop[k2]) * G_; g = abs(H[j] - H[i]) / d
                if g > steep: continue
                c2 = c + d * (1 + (g / .11) ** 2 + (.35 if dk else 0)); s2 = (j, k2)
                if c2 < best_.get(s2, 1e9): best_[s2] = c2; prev_[s2] = s; heapq.heappush(heap, (c2, s2))
        return None
    left_ = blind + [r for r in roads if getattr(r, 'origin', None) in late and not r.loop and r.end[1] and r.end[1].t == 'dead']; found = 0
    for r in left_:
        for o in roads: o.host_ = next((E.host for E in o.end if E and E.t == 'T' and E.host is r), None)
        w = None
        for steep, reach in ((.20, 420), (.30, 420), (.30, 800), (.42, 800)):
            w = w or wind(r, steep, reach)
        if not w: log('  still blind', r.name, r.p[-1].round()); continue
        c, back, q, o, s = w; r.p = resample(np.vstack([cut(r, 0, length(r) - back)[:-1], q]), 4); r.end[1] = End('T', o, project(o, q[-1])[1], project(o, q[-2])[2]); TEES.setdefault(id(o), []).append(r.end[1]); moved(r, r); put(r); found += 1; log('  led on', r.name, r.p[-1].round(), 'to', o.name, round(length(r)), 'm')
    for r in turned: flip(r)
    log(len(left_), 'more on difficult ground,', found, 'of them led on')
    # Unpaved paths through forest, fields and hills: each leaves a road, winds over the land where it is gentle and comes out on another road, a good way off. src/track.cpp knows them by the end of their name.
    rng = np.random.default_rng(11); spots = []
    for r in roads:
        if wild and r.kind in ('main', 'small'): spots += [(r, s, sd) for s in np.arange(60, length(r) - 60, 90) for sd in (1, -1) if wild(*at(r, s)[0])]
    made, tried, far = [], [], 0.
    for k in rng.permutation(len(spots)):
        h, s, sd = spots[k]; c, u = at(h, s); n = left(u) * sd; p = np.array([c + n * d for d in np.arange(HW[h.kind] - .5, 42, 4)])
        if len(made) >= 34: break
        if any(np.hypot(*(c - x)) < 260 for x in tried) or any(E.host is h and abs(E.s - s) < 40 for q in roads for E in q.end if E and E.t == 'T') or not all(land(*x) and wild(*x) for x in p[2:]) or min(np.hypot(*(q - x).T).min() - HW[o.kind] for o, q, *_ in line.values() for x in p[3:] if o is not h) < 22: continue
        tried.append(c); r = Road('small', NAMES[len(made) % len(NAMES)] + ' Path', p); r.origin = r.name; r.names = {r.name}; r.least = 230 + 200 * rng.random(); r.host_ = None; r.end = [End('T', h, s, sd), End('dead')]; w = wind(r, .15, 560)
        if not w: continue
        c, back, q, o, s = w; r.p = resample(np.vstack([cut(r, 0, length(r) - back)[:-1], q]), 4); r.end[1] = End('T', o, project(o, q[-1])[1], project(o, q[-2])[2]); [TEES.setdefault(id(E.host), []).append(E) for E in r.end]; roads.append(r); put(r); made.append(r); far += length(r)
    log(len(made), 'paths', round(far / 1000, 1), 'km'); return roads
NAMES = ['Fox', 'Cedar', 'Charcoal', 'Fern', 'Heron', 'Millstone', 'Old Pilgrim', 'Bamboo', 'Hunter', 'Shepherd', 'Moss', 'Badger', 'Spring', 'Woodcutter', 'Meadow', 'Birch', 'Lookout', 'Stone', 'Rice', 'Deer', 'Hollow', 'Ridge', 'Firefly', 'Owl', 'Stream', 'Maple', 'Tea', 'Crow', 'Clover', 'Saddle', 'Wagon', 'Pheasant', 'Quarry', 'Mist']
# ------------------------------------------------------------------ whole network
CLOVER = [('Shuto Ring', 'West Kaigan Highway'), ('Shuto Ring', 'Neon Highway')]
TRUMPET = [('West Kaigan Highway', 0, 'Yama Highway'), ('Neon Highway', 0, 'Yama Highway'), ('Yama Highway', 1, 'Neon Highway'), ('Hills Highway', 0, 'Yama Highway'), ('Hills Highway', 1, 'Neon Highway'), ('Neon Highway', 1, 'Shuto Ring')]
DIAMOND = [('Shuto Ring', 'Pine Valley Road'), ('Shuto Ring', 'Temple Highway', (1155, 640)), ('Shuto Ring', 'Lake Avenue'), ('Shuto Ring', 'Garden Avenue', (570, 815)), ('Shuto Ring', 'Ring West'), ('Shuto Ring', 'Kitsune Pass', (1103, 405)), ('Shuto Ring', 'South Avenue'),
    ('Yama Highway', 'Summit Avenue'), ('Yama Highway', 'Wind Farm Road'), ('Hills Highway', 'Skyline Boulevard'), ('Yama Highway', 'Riverside Avenue'), ('Yama Highway', 'Stadium Road'), ('West Kaigan Highway', 'Lake Avenue'), ('Neon Highway', 'Riverside Avenue')]
# roads on another level in the city: name, +1 over or -1 under the streets, the two main roads it joins and about where
LEVELS = [('Ginza Flyover', 1, 'Riverside Avenue', (605, 1401), 'Central Avenue', (1490, 1620)), ('Harbour Flyover', 1, 'Akiba Dori', (1758, 769), 'Fuji Street', (1857, 1511)), ('Museum Flyover', 1, 'Akiba Dori', (835, 532), 'Central Avenue', (1102, 183)),
          ('Central Tunnel', -1, 'Station Street', (874, 1414), 'Central Avenue', (1603, 1073)), ('Akiba Tunnel', -1, 'Akiba Dori', (1199, 294), 'Central Avenue', (201, 295))]
def levels(roads, log=print):
    out = []
    for name, up, a, pa, b, pb in LEVELS:
        A, B = (min((r for r in roads if n in getattr(r, 'names', {r.name}) and r.kind == 'main'), key=lambda r, p=p: project(r, np.array(p, float))[0]) for n, p in ((a, pa), (b, pb))); (sa, ca), (sb, cb) = (project(h, np.array(p, float))[1::2] for h, p in ((A, pa), (B, pb)))
        na, nb = (left(at(h, s)[1]) * (1 if left(at(h, s)[1]) @ v > 0 else -1) for h, s, v in ((A, sa, cb - ca), (B, sb, ca - cb))); m = np.hypot(*(cb - ca)) * .4; t = np.linspace(0, 1, 260)[:, None]
        r = Road('main', name, resample((1 - t) ** 3 * ca + 3 * (1 - t) ** 2 * t * (ca + na * m) + 3 * (1 - t) * t * t * (cb + nb * m) + t ** 3 * cb, 4)); r.level = up; r.origin = name; r.names = {name}; r.end = [End('T', A, sa), End('T', B, sb)]; tee(r, 0); tee(r, 1); out.append(r); log(name, round(length(r)), 'm')
    return out
def build(verbose=True, region=None, open_=None, ground=None, land=None, wild=None):
    roads, rings = load(); log = print if verbose else (lambda *a: None)
    for n, x, z, rad in rings: a = np.arange(0, 2 * math.pi, 4 / rad); roads.append(Road('ring', n, np.stack([x + rad * np.cos(a), z + rad * np.sin(a)], 1), True))   # clockwise seen from above with z to the south: left-hand traffic
    for r in roads:
        r.origin = r.name; r.names = {r.name}
        if r.kind in ('main', 'small', 'rail') and len(r.p) > 6: corners(r)
        for n, x, z, rad in rings:                # roads meet a roundabout at its edge
            if r.kind == 'main':
                k = np.hypot(r.p[:, 0] - x, r.p[:, 1] - z) > rad + 3
                if not k.all(): i = np.nonzero(k)[0]; r.p = r.p[i[0]:i[-1] + 1]
    # terminating main roads run on over the motorway to the far ramps of their diamond
    for hn, mn, *_ in DIAMOND:
        h = next(r for r in roads if r.name == hn); m = next(r for r in roads if r.name == mn)
        for e in (0, 1):
            d, s, side, c = project(h, m.p[-1 if e else 0])
            if d < 60:
                p = m.p if e else m.p[::-1]; k = np.array([project(h, q)[0] for q in p[-60:]]) > 45; q = p[:len(p) - min(60, len(p)) + (np.nonzero(k)[0][-1] if k.any() else 0) + 1]; u = at(h, s)[1]; n = left(u); n = n if (c - q[-1]) @ n > 0 else -n
                p = resample(hermite(np.vstack([q[::6], q[-1:], (c + n * 1)[None], (c + n * 40)[None], (c + n * 97)[None]])), 4); m.p = p if e else p[::-1].copy(); m.stop = (e,); corners(m)
    a, b = (next(r for r in roads if r.name == n) for n in ('Coast Line', 'Loop Line')); s = project(b, a.p[0])[1] + 70; c, u = at(b, s); k = cum(a) > 190; q = a.p[k]; v = q[0] - q[3]; v = v / np.hypot(*v); m = np.hypot(*(c - q[0])) * .4; t = np.linspace(0, 1, 60)[:, None]
    u = u if u @ v > 0 else -u; q = np.vstack([((1 - t) ** 3 * q[0] + 3 * (1 - t) ** 2 * t * (q[0] + v * m) + 3 * (1 - t) * t * t * (c - u * m) + t ** 3 * c)[::-1], q[1:]]); a.p = resample(q, 4)   # the coast railway runs into the loop line, along it at the end
    join(roads); a.end[0] = End('merge', b, s, 1); by = lambda n: [r for r in roads if n in getattr(r, 'names', ())]
    for r in roads:
        for e in (0, 1):
            if r.end[e] and r.end[e].t == 'T' and any(d[1] in r.names for d in DIAMOND) and min(project(h, r.p[-1 if e else 0])[0] for h in roads if h.kind in LANE) < 110 and e in getattr(r, 'stop', ()): r.end[e] = End('stop')
    for r in list(roads):
        for e in (0, 1):
            if r.end[e] and r.end[e].t == 'T': tee(r, e)
    split_crossings(roads); ramps = []
    find = lambda n: next(r for r in roads if r.name == n)
    A, B = find('West Kaigan Highway'), find('Yama Highway'); q = np.vstack([A.p, B.p[1:]]); j = len(A.p) - 1; d = np.abs(np.arange(len(q)) - j) * 4.; w = np.clip(1.5 - d / 160, 0, 1)[:, None]; q = q + (smooth(q, 45, 4, False) - q) * w; A.p, B.p = q[:j + 1].copy(), q[j:].copy()  # one flowing line through the joint
    find('West Kaigan Highway').end[1] = End('butt', find('Yama Highway'), at=0); find('Yama Highway').end[0] = End('butt', find('West Kaigan Highway'), at=1)
    for a, b in CLOVER:
        h, g = find(a), find(b); x = crossings(h, g); log('clover', a, b, [(round(c[2][0]), round(c[2][1])) for c in x]); ramps += clover(h, x[0][0], g, x[0][1], x[0][2], a + ' x ' + b)
    for a, e, b in TRUMPET:
        g, h = find(a), find(b); end = g.p[-1 if e else 0]; hh = Road(h.kind, '', h.p, h.loop)
        if g is h: hh.p = h.p[:len(h.p) - 200] if e else h.p[200:]
        d, s, side, c = project(hh, end); log('trumpet', a, b, round(d)); s += 0 if (g is not h or e) else 800; ramps += trumpet(h, s, g, e, a + ' to ' + b)
    for a, b, *w in DIAMOND:
        h = find(a); done = False; hits = [(m, x) for m in by(b) for x in crossings(h, m)]
        if w: hits.sort(key=lambda q: np.hypot(*(q[1][2] - W(w[0]))))
        for m, x in hits[:1]:
            if 1:
                busy = [E.s for r in roads for E in r.end if E and E.t == 'T' and E.host is m]; J = max((92, 104, 80, 118, 132, 146), key=lambda j: (min([abs(x[1] + k * j - q) for q in busy for k in (1, -1)] + [32]), -abs(j - 92)))
                ramps += diamond(h, x[0], m, x[1], x[2], b + ' interchange', J); done = True
            if done: break
        if not done: log('NO DIAMOND', a, b)
    roads += ramps
    if region: st = shoot(roads, region); log(len(st), 'local streets', round(sum(map(length, st)) / 1000, 1), 'km'); roads += st
    if open_: connect(roads, open_, ground, log, land, wild); roads += levels(roads, log)
    return roads

if __name__ == '__main__':
    from view import svg; R = build(); svg(sys.argv[1], R, tuple(map(float, sys.argv[2:6])) if len(sys.argv) > 5 else (-3400, -3400, 3400, 3400), names=len(sys.argv) <= 5, width=lambda r: 2 * HW[r.kind], marks=[(*r.p[-1 if e else 0], {'T': '#0c0', 'dead': '#f0f', 'butt': '#fa0', 'stop': '#0cc', 'open': '#888', 'merge': '#0a7', 'lead': '#000'}[r.end[e].t], 9) for r in R for e in (0, 1) if r.end[e]]); print(len(R))
