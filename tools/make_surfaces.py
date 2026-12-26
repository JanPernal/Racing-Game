# Turns the scans in scans/ into the surface pictures the game loads, assets/surfaces/<layer>_{c,n,r}.jpg.
# Run:  Blender -b --factory-startup --python tools/make_surfaces.py [-- layer numbers]
# c: colour, n: slope to the right, slope downwards, height; r: roughness, occlusion, cut-out. Layer numbers match enum Layer in src/shared.h.
import bpy, numpy as np, os, subprocess, glob, sys
ONLY = [int(a) for a in sys.argv[sys.argv.index('--') + 1:]] if '--' in sys.argv else range(99)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC, OUT = os.path.join(ROOT, 'scans'), os.path.join(ROOT, 'assets', 'surfaces'); os.makedirs(OUT, exist_ok=True)
# layer: folder, mean brightness wanted (None keeps it), how much of the colour cast to keep, output size
SURF = {0: ('asphalt_track', .075, .1, 2048), 1: ('concrete_pavement', .26, .6, 2048), 2: ('concrete_wall_008', .25, .35, 2048), 8: ('asphalt_02', .095, .05, 2048), 9: ('road_damaged_clean', .080, 0, 2048),
        10: ('chinese_cedar_bark', None, .8, 1024), 11: ('sakura_bark', None, .8, 1024), 12: ('japanese_zelkova_bark', None, .75, 1024), 13: ('rock_face_03', .15, .45, 2048), 14: ('mossy_rock', .13, .8, 2048), 15: ('forest_leaves_02', .075, .75, 2048),
        16: ('leafy_grass', .075, 1, 2048), 17: ('white_rough_plaster', .42, .8, 1024), 18: ('painted_metal_shutter', .40, .5, 1024), 19: ('box_profile_metal_sheet', .40, 0, 1024),
        31: ('red_brick', .16, .85, 2048), 32: ('brick_wall_006', .17, .8, 2048), 33: ('rust_coarse_01', .085, .9, 1024), 34: ('green_metal_rust', .40, 0, 1024), 35: ('cracked_concrete_wall', .30, .55, 2048), 36: ('sparse_grass', .070, 1, 2048)}
OBJ = {21: ('concrete_road_barrier', 'concrete_road_barrier'), 22: ('exterior_aircon_unit', 'exterior_aircon_unit_01'), 23: ('fern_02', 'fern_02'), 24: ('modular_electricity_poles', 'modular_electricity_poles'), 25: ('modular_electricity_poles', 'modular_electricity_poles_pieces'),
       26: ('rock_moss_set_01', 'rock_moss_set_01'), 27: ('shrub_01', 'shrub_01'), 28: ('street_lamp_01', 'street_lamp_01'), 29: ('utility_box_01', 'utility_box_01'), 30: ('water_manhole_cover', 'water_manhole_cover')}
def read(path): # raw file values, top row first
    im = bpy.data.images.load(path); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); alpha = im.depth in (32, 64); bpy.data.images.remove(im); return a.reshape(h, w, 4)[::-1], alpha
def lin(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def half(a): h, w = a.shape[:2]; return a.reshape(h // 2, 2, w // 2, 2, -1).mean((1, 3))
def fit(a, size):
    while a.shape[0] > size: a = half(a)
    return a
def write(name, a):
    h, w = a.shape[:2]; p = os.path.join(OUT, name + '.jpg'); raw = (np.clip(a[..., :3], 0, 1) * 255 + .5).astype(np.uint8).tobytes()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-i', '-', '-pix_fmt', 'yuvj444p', '-q:v', '3', p], input=raw, check=True)
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def put(layer, col, nor, rough, ao, height, cut, mean=None, cast=1, size=1024, mask=None): # mask goes in place of the height
    punch = {0: 1.5, 8: 1.45, 9: 1.7}.get(layer, 1) # the asphalt scans were taken in flat light
    c = fit(lin(col[..., :3]), size); lum = c @ np.array([.2126, .7152, .0722], np.float32); m = c.reshape(-1, 3).mean(0); g = float(lum.mean())
    c = c * (g / m) ** (1 - cast)                      # take out part of the colour cast
    c = g * (np.maximum(c, 1e-5) / g) ** punch; g = float((c @ np.array([.2126, .7152, .0722], np.float32)).mean())
    if mean: c = c * mean / g
    n = fit(nor[..., :3] * 2 - 1, size); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-6; one = np.ones(c.shape[:2], np.float32)
    f = lambda x: one if x is None else fit(x[..., None], size)[..., 0]
    hgt = f(height); lo, hi = np.percentile(hgt, (1, 99)); hgt = (hgt - lo) / max(hi - lo, 1e-4) if height is not None else one * .5
    if mask is not None: hgt = f(mask)
    write(f'{layer:02d}_c', srgb(c)); write(f'{layer:02d}_n', np.stack((n[..., 0] * .5 + .5, -n[..., 1] * .5 + .5, hgt), 2)); write(f'{layer:02d}_r', np.stack((f(rough), f(ao), f(cut)), 2)); print('layer', layer, 'mean', round(g, 3), '->', mean or round(g, 3), flush=True)
for l, (d, mean, cast, size) in SURF.items():
    if l not in ONLY: continue
    p = os.path.join(SRC, 'surfaces', d); arm = read(p + '/arm.jpg')[0]; dif = read(p + '/Diffuse.jpg')[0]; put(l, dif, read(p + '/nor_gl.jpg')[0], arm[..., 1], arm[..., 0], read(p + '/Displacement.jpg')[0][..., 0], None, mean, cast, size, smooth(-.03, .03, dif[..., 1] - dif[..., 0]) if l == 34 else None) # green is paint, anything redder shows through it
for l, (d, f) in OBJ.items():
    if l not in ONLY: continue
    p = os.path.join(SRC, 'objects', d, 'textures', f); find = lambda k: (glob.glob(p + '_' + k + '_2k.*') or [None])[0]; dif, has = read(find('diff')); arm = read(find('arm') or find('rough'))[0]; ao = arm[..., 0] if find('arm') else None; nor = read(find('nor_gl'))[0]
    cut = np.clip((.985 - arm[..., 1]) / .05, 0, 1) if l == 23 else None # around the leaves the roughness picture is plain white, which gives their outline
    put(l, dif, nor, arm[..., 1], ao, None, cut)
p = os.path.join(SRC, 'extra', 'LeafSet024', 'LeafSet024_2K-JPG_'); k = lambda n: read(p + n + '.jpg')[0]
if 20 in ONLY: put(20, k('Color'), k('NormalGL'), k('Roughness')[..., 0], None, None, k('Opacity')[..., 0])
p = os.path.join(SRC, 'extra', 'SurfaceImperfections003', 'SurfaceImperfections003_2K-JPG_')
if 5 in ONLY: s = k('Color'); put(5, s, k('NormalGL'), s[..., 0], None, None, None)
k = lambda f, n: read(os.path.join(SRC, 'extra', f, f + '_2K-JPG_' + n + '.jpg'))[0]
if 37 in ONLY: a = k('Scratches005', 'Opacity'); put(37, a, k('Scratches005', 'NormalGL'), None, None, None, None, mask=np.clip(a[..., 0] * 1.6, 0, 1)) # only the mask and the slopes count
if 38 in ONLY: c = k('PaintedMetal006', 'Color'); put(38, c, k('PaintedMetal006', 'NormalGL'), k('PaintedMetal006', 'Roughness')[..., 0], k('PaintedMetal006', 'AmbientOcclusion')[..., 0], None, None, mask=smooth(-.05, .12, c[..., 1] - c[..., 0]))
if 39 in ONLY: put(39, k('Grass004', 'Color'), k('Grass004', 'NormalGL'), k('Grass004', 'Roughness')[..., 0], k('Grass004', 'AmbientOcclusion')[..., 0], k('Grass004', 'Displacement')[..., 0], None, .075, 1, 2048)
# The skies become cloud maps of the upper half of the sky, assets/surfaces/sky<k>.jpg: red how thick the cloud is, green how bright against its surroundings. The game lights them with its own sun.
def blur(a, r): # box blur that wraps around the horizon, applied three times
    for _ in range(3):
        for ax, k in ((1, r), (0, r // 2)):
            p = np.pad(a, [(k + 1, k), (0, 0)] if ax == 0 else [(0, 0), (k + 1, k)], mode='edge' if ax == 0 else 'wrap').astype(np.float64); c = p.cumsum(ax); n = 2 * k + 1; a = ((c[n:] - c[:-n]) if ax == 0 else (c[:, n:] - c[:, :-n])) / n
    return a.astype(np.float32)
# file, colour ratio (blue to red) of open sky and of cloud, everything counts as cloud
SKY = [('kloofendal_48d_partly_cloudy_puresky', 2.6, 1.45, 0), ('citrus_orchard_road_puresky', 1.75, 1.15, 0), ('belfast_sunset_puresky', 1.75, 1.12, 0), ('kloofendal_overcast_puresky', 2, 1, 1)]
for k, (f, sky, cloud, solid) in enumerate(SKY):
    if 90 + k not in ONLY: continue
    a = read(os.path.join(SRC, 'skies', f + '.hdr'))[0][:, :, :3]; a = a[:a.shape[0] // 2]; L = np.log(np.maximum(a @ np.array([.2126, .7152, .0722], np.float32), 1e-4)); ratio = a[..., 2] / np.maximum(a[..., 0], 1e-4)
    print('sky', k, a.shape, 'ratio', np.round(np.percentile(ratio, (2, 10, 25, 50, 75, 90, 98)), 2)); thick = np.ones(L.shape, np.float32) if solid else np.clip((sky - ratio) / (sky - cloud), 0, 1); thick = thick * thick * (3 - 2 * thick)
    if k == 0: # blue shade in the middle of a cloud is still cloud: close thin spots up to 100 pixels wide, except in the row of small clouds on the horizon
        s = half(half(half(thick[..., None])))[..., 0]; near = lambda a, f: f(f(f(a, np.roll(a, 1, 1)), np.roll(a, -1, 1)), f(np.pad(a, ((1, 0), (0, 0)), mode='edge')[:-1], np.pad(a, ((0, 1), (0, 0)), mode='edge')[1:]))
        for f in (np.maximum, np.minimum):
            for _ in range(9): s = near(s, f)
        s = blur(s.repeat(8, 0).repeat(8, 1), 9); thick = np.maximum(thick, np.clip(s * 1.35 - .30, 0, 1) * np.clip((thick - .05) / .20, 0, 1) * np.clip((880 - np.arange(1024)[:, None]) / 60, 0, 1))
    w = blur(thick + .02, 160); shade = L - blur(L * (thick + .02), 160) / w; write(f'sky{k}', np.stack((thick, np.clip(.5 + shade * .42, 0, 1), np.zeros_like(thick)), 2))
