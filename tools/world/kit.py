# Shared kit of the model packs of the big map. A pack is one file, tools/world/<pack>.py; it is built by
#   tools/world/build.sh <pack>     -> assets/packs/<pack>.nsm (geometry) + assets/packs/<pack>.txt (what the engine needs to place it)
# See docs/assets.md for the rules. Axes are the engine's: x right, y up, +z the front. Metres.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import make_assets as A
from make_assets import M, V, MAT, emit, bpy
ROOT = A.ROOT; PACK = os.path.splitext(os.path.basename(sys.argv[sys.argv.index('--python') + 1]))[0]; TEXT = []; ONLY = sys.argv[sys.argv.index('--') + 1].split(',') if '--' in sys.argv else None
KINDS = {'tower', 'mid', 'low', 'modern', 'suburb', 'coast', 'trad', 'inn', 'temple', 'landmark', 'station', 'prop', 'plant', 'rock', 'rail', 'vehicle'}

def curtain(style=0, seed=0, tone=0): return style | (seed & 255) << 3 | tone << 11   # parameter of the CURTAIN material
def housewin(w, h, seed=0): return (seed & 63) | round(w * 10) << 6 | round(h * 10) << 12  # parameter of HOUSEWIN for one pane of w x h metres, uv in metres from its lower left corner
def sign_uv(kind, i): # corners (0,0) (1,0) (1,1) (0,1) of a picture in the sign atlas; same layout as atlasRect() in src/scene.h
    w, h, x, y = {0: (256, 1024, i % 16 * 256, 0), 1: (1024, 256, i % 4 * 1024, 1024 + i // 4 % 4 * 256), 2: (1024, 1024, i % 4 * 1024, 2048), 3: (1024, 512, i % 4 * 1024, 3072)}.get(kind) or (512, 512, i % 8 * 512, 3584)
    a, b, c, d = (x + 3) / 4096, (y + 3) / 4096, (x + w - 3) / 4096, (y + h - 3) / 4096; return [(a, d), (c, d), (c, b), (a, b)]
def wall(m, x0, x1, y0, y1, z, mat, col=(1, 1, 1), par=0, side='f', u0=0): # upright rectangle with uv in metres. side f: faces +z at depth z; b: faces -z; r: faces +x (x0..x1 run along -z, z is the x position); l: faces -x (x0..x1 run along +z)
    P = {'f': lambda a, y: (a, y, z), 'b': lambda a, y: (-a, y, z), 'r': lambda a, y: (z, y, -a), 'l': lambda a, y: (z, y, a)}[side]
    m.poly([P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)], mat, col, par, [(u0, y0), (u0 + x1 - x0, y0), (u0 + x1 - x0, y1), (u0, y1)])
def model(name, make, kind, hx=0, hz=0, h=0, lods=3, far=None, boxes=None, lights=(), centre=False, plant=False, traced=True, bevel=0, tags='', weight=1.0, breaks=0):
    """make(lod) returns an M. Buildings: origin in the middle of the FRONT wall at ground level, body reaching back to z = -2*hz, foundation down to y = -2.5. centre=True: origin in the middle (props, plants, landmarks, vehicles).
    boxes: solid parts for collisions, (cx, cz, half x, half z, y0, y1); None = the whole footprint up to h; [] = nothing solid. lights: (x, y, z, r, g, b, radius, size[, cos of cone, dx, dy, dz]).
    far: distances in metres at which detail level 0, 1, 2 ends. breaks: speed in m/s of a car that knocks it over (0 = never)."""
    if ONLY and not any(name.startswith(o) for o in ONLY): return
    assert kind in KINDS and len(name) <= 20 and '_' not in name, name
    for l in range(lods): emit(f'{name}_{l}', make(l), bevel if l == 0 else 0, 1, leaf=plant)
    r = max(max(math.hypot(v[0], v[2]) for v in o[1]) for o in A.OUT[-lods:]); far = list(far or ((40 + r * 6, 220 + r * 24, 1200 + r * 110) if kind != 'prop' else (15 + r * 14, 120 + r * 70, 400 + r * 160)))
    if far and lods < 3: far[lods - 1] = max(far)
    if boxes is None: boxes = [(0, 0 if centre else -hz, hx, hz, -2.5, h)]
    TEXT.append(f"model {name} {kind} {hx:.2f} {hz:.2f} {h:.2f} {' '.join('%.0f' % f for f in (far + [0, 0, 0])[:3])} {int(centre)} {int(plant)} {int(traced)} {weight:.2f} {breaks:.1f} {tags or '-'}")
    for b in boxes: TEXT.append('box ' + ' '.join('%.2f' % x for x in b))
    for q in lights: TEXT.append('light ' + ' '.join('%.3f' % x for x in (tuple(q) + (-2, 0, -1, 0))[:12]))
def done():
    out = os.path.join(ROOT, 'build', 'try') if ONLY else os.path.join(ROOT, 'assets', 'packs'); os.makedirs(out, exist_ok=True)
    A.write(os.path.join(out, PACK + '.nsm')); open(os.path.join(out, PACK + '.txt'), 'w').write('\n'.join(TEXT) + '\n'); print(PACK, len([t for t in TEXT if t.startswith('model')]), 'models')
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
