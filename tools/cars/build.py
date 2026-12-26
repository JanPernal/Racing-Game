# All cars of the game: python3 tools/cars/build.py [car...] writes assets/cars.nsm and assets/cars.txt (needs numpy; Blender's own Python has it). With names only those are made anew, the others come from build/cars.
import sys, os, pickle, importlib; from concurrent.futures import ProcessPoolExecutor as Pool
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(D, '..', '..'); sys.path.insert(0, D); from kit import *; from cabin import steering
CARS = ['gt', 'v10', 'rs', 'v8', 'x9', 'ev', 'kei', 'saloon', 'hatch', 'van'] # the order of CARS in src/physics.cpp
def job(a):
    name, k, lod = a; m = importlib.import_module(name); out = [(f'{name}_body_{lod}', pack(m.make(lod), k))]
    if lod < 2: out += [(f'{name}_wheel{r}_{lod}', pack(m.rim(lod, r == 1), k, m.R)) for r in (0, 1)]
    if lod == 0: out += [(f'{name}_brake{r}_0', pack(m.brake(r == 1), k)) for r in (0, 1)] + [(f'{name}_steering_0', pack(steering(0, m.T), k))]
    return out
def main():
    keep = os.path.join(ROOT, 'build', 'cars'); os.makedirs(keep, exist_ok=True); path = lambda n, l: os.path.join(keep, f'{n}_{l}'); todo = [(n, k, l) for k, n in enumerate(CARS) for l in (0, 1, 2) if n in sys.argv[1:] or len(sys.argv) == 1 or not os.path.exists(path(n, l))]
    with Pool(4) as p:
        for (n, k, l), r in zip(todo, p.map(job, todo)): pickle.dump(r, open(path(n, l), 'wb'))
    models = [m for n in CARS for l in (0, 1, 2) for m in pickle.load(open(path(n, l), 'rb'))]; write(os.path.join(ROOT, 'assets', 'cars.nsm'), models)
    with open(os.path.join(ROOT, 'assets', 'cars.txt'), 'w') as o: # what src/scene.cpp reads: struct Cabin, then the axles ahead of and behind the middle, the radius of the wheels and half the track in front and behind
        for n in CARS: m = importlib.import_module(n); o.write(f'{n} {m.C.row()} {m.WB[0]} {m.WB[1]} {m.R} {m.TRACK[0]} {m.TRACK[1]}\n')
    for n in CARS: print(f'{n:5s}', '  '.join(f'{a.split("_", 1)[1]} {len(v[1])}' for a, v in models if a.startswith(n + '_')))
    print(f"{os.path.getsize(os.path.join(ROOT, 'assets', 'cars.nsm')) / 1e6:.1f} MB")
if __name__ == '__main__': main()
