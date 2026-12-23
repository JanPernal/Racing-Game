# Draws the compiled plan as SVG for checking: view.py out.svg [x0 z0 x1 z1]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
C = {'small': '#111', 'main': '#07f', 'highway': '#d9a400', 'autobahn': '#f03', 'rail': '#93c', 'ramp': '#0a7', 'ring': '#07f'}
def svg(fn, roads, box, size=1800, names=True, marks=(), width=None):
    x0, z0, x1, z1 = box; k = (x1 - x0) / size; o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="{x0} {z0} {x1-x0} {z1-z0}"><rect x="{x0}" y="{z0}" width="{x1-x0}" height="{z1-z0}" fill="white"/>']
    for r in roads: o.append(f'<polyline points="{" ".join("%.0f,%.0f" % (q[0], q[1]) for q in (list(r.p) + ([r.p[0]] if r.loop else [])))}" fill="none" stroke="{C[r.kind]}" stroke-width="{max(1.6 * k, width(r) if width else 0):.1f}" stroke-opacity=".8"/>')
    if names:
        for r in roads: m = r.p[len(r.p) // 2]; o.append(f'<text x="{m[0]:.0f}" y="{m[1]:.0f}" font-size="{11*k:.0f}" font-family="Helvetica" fill="{C[r.kind]}">{r.name}</text>')
    for x, z, c, rad in marks: o.append(f'<circle cx="{x:.0f}" cy="{z:.0f}" r="{rad}" fill="{c}" fill-opacity=".7"/>')
    open(fn, 'w').write('\n'.join(o) + '</svg>')
if __name__ == '__main__':
    import plan; r, rings = plan.load(); svg(sys.argv[1], r, tuple(map(float, sys.argv[2:6])) if len(sys.argv) > 5 else (-3400, -3400, 3400, 3400)); print(len(r), {k: round(sum(__import__('numpy').hypot(*__import__('numpy').diff(q.p, axis=0).T).sum() for q in r if q.kind == k) / 1000, 1) for k in C})
