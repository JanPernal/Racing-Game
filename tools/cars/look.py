# look.py <car> <what> <out.png> [views...] : draws a car with Blender's Cycles. what: shape (the bare body) or 0, 1, 2 (a detail level). Views: side front rear top f34 r34 in, or x,y,s,tx,ty,ts,lens
# Run by: Blender -b --factory-startup -P tools/cars/look.py -- gt shape out.png side
import sys, os, math, importlib; import numpy as np, bpy; from mathutils import Vector, Matrix
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); import kit; from kit import *
a = sys.argv[sys.argv.index('--') + 1:]; name, what, out = a[:3]; views = a[3:] or ['f34']; mod = importlib.import_module(name); C = Car(0 if what == 'shape' else int(what))
if what == 'shape': K = Skin(mod.body, (-1.05, *mod.box_[0][1:]), mod.box_[1], .030); K.to(C)
else:
    l = int(what); C = mod.make(l); G = kit.Car(l) if l else __import__('cabin').steering(l, mod.T); k_, q_ = math.cos(-.40), math.sin(-.40)
    for p, n, t, m, c, u in zip(G.P, G.N, G.T, G.M, G.C, G.U): r = np.array([[1, 0, 0], [0, k_, -q_], [0, q_, k_]]); C.add(p @ r.T + A(mod.C.x, mod.C.wheelY, mod.C.wheelS), n @ r.T, t - t.min(), m, c, u)
    print('car', sum(len(t) for t in C.T))
    for k, (s, x) in enumerate(((mod.WB[0], mod.TRACK[0]), (-mod.WB[1], mod.TRACK[1]))):
        w = mod.rim(l, bool(k)); q = kit.caliper(l) if l == 0 else None; print('wheel', sum(len(t) for t in w.T))
        for part in filter(None, (w, q)):
            for p, n, t, m, c, u in zip(part.P, part.N, part.T, part.M, part.C, part.U): C.add(p + A(x, mod.R, s), n, t - t.min(), m, c, u, True)
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
Z = lambda p: np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1) @ np.diag([1, 1, 1.]) # engine-like: x right, y up, s forward -> Blender: x right, -y forward, z up
P, N, T, M, L = Z(np.vstack(C.P)), Z(np.vstack(C.N)), np.vstack(C.T), np.concatenate(C.M), np.vstack(C.C); M = np.where((M >= 64) & (M < 100), M - 64, M); print(len(T), 'triangles')
me = bpy.data.meshes.new('car'); me.from_pydata(P.tolist(), [], T.tolist()); g = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); w = (g * N[T].sum(1)).sum(1) < -1e-9; print('against their normal:', int(w.sum()), {int(k): int((M[w] == k).sum()) for k in np.unique(M[w])})
me.normals_split_custom_set_from_vertices(N.tolist()); ob = bpy.data.objects.new('car', me); sc.collection.objects.link(ob); at = me.color_attributes.new('col', 'FLOAT_COLOR', 'CORNER'); at.data.foreach_set('color', np.concatenate([np.repeat(L, 3, 0), np.ones((len(T) * 3, 1))], 1).ravel())
def mat(k):
    m = bpy.data.materials.new(str(k)); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; I = b.inputs; at = n.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'col'
    paint = tuple(getattr(mod, 'colour', (.10, .11, .125))); X = {PAINT: (paint, .32, .75, 1), GLASS: ((.9, .95, .93), 0, 0, 0), TINT: ((.12, .13, .13), 0, 0, 0), LENS: ((1, 1, 1), 0, 0, 0), REDLENS: ((.6, .01, .01), .05, 0, 0), BLACK: ((.006,) * 3, .08, 0, 1), CHROME: ((.75,) * 3, .12, 1, 0), PLASTIC: ((.02,) * 3, .55, 0, 0), WIPER: ((.02,) * 3, .55, 0, 0), CARBON: ((.015,) * 3, .3, 0, 1), BULB: ((1, 1, 1), .1, 0, 0), DRL: ((1, 1, 1), .1, 0, 0), TAIL: ((.8, .02, .01), .1, 0, 0), BRAKE: ((.5, .01, .01), .1, 0, 0), BLINK: ((.8, .3, .02), .1, 0, 0), BOWL: ((.45,) * 3, .15, 1, 0), PLATE: ((.8, .8, .78), .4, 0, 0), UNDER: ((.01,) * 3, .8, 0, 0), SEAL: ((.012,) * 3, .6, 0, 0), REVERSE: ((.7,) * 3, .1, 0, 0), HONEY: ((.012,) * 3, .4, 0, 0), MIRROR: ((.9,) * 3, .02, 1, 0), TYRE: ((.02,) * 3, .75, 0, 0), RIMC: ((.42, .42, .43), .25, 1, 0), DISC: ((.35,) * 3, .35, 1, 0), CALIPER: ((.6,) * 3, .3, 0, 1), SCREEN: ((.02, .05, .08), .1, 0, 0), DIALS: ((.03,) * 3, .3, 0, 0), BRUSHED: ((.6,) * 3, .3, 1, 0), WOOD: ((.15, .07, .03), .4, 0, 0), ENAMEL: ((1, 1, 1), .15, 0, 1), LEATHER: ((1, 1, 1), .5, 0, 0), SUEDE: ((1, 1, 1), .9, 0, 0), CLOTH: ((1, 1, 1), .9, 0, 0), CARPET: ((1, 1, 1), .95, 0, 0), HEAD: ((1, 1, 1), .9, 0, 0), SOFT: ((1, 1, 1), .6, 0, 0), DIALS2: ((.03,) * 3, .3, 0, 0), DIAL_REV: ((.03,) * 3, .3, 0, 0), DIAL_V: ((.03,) * 3, .3, 0, 0), DIAL_BOOST: ((.03,) * 3, .3, 0, 0), DIAL_STILL: ((.03,) * 3, .3, 0, 0), STITCH: ((1, 1, 1), .8, 0, 0), BELT: ((1, 1, 1), .7, 0, 0), AMBIENT: ((.6, .8, 1), .5, 0, 0)}
    c, r, me_, co = X.get(k, ((.5, 0, .5), .5, 0, 0)); I['Roughness'].default_value = r; I['Metallic'].default_value = me_; I['Coat Weight'].default_value = co; I['Coat Roughness'].default_value = .03
    if k in (ENAMEL, LEATHER, SUEDE, CLOTH, CARPET, HEAD, SOFT, STITCH, BELT, CALIPER, RIMC): n.links.new(at.outputs[0], I['Base Color'])
    else: I['Base Color'].default_value = (*c, 1)
    if k in (GLASS, TINT, LENS): # thin panes: see through, reflect at a flat angle
        t = n.nodes.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (*c, 1); gl = n.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .01; fr = n.nodes.new('ShaderNodeFresnel'); mx = n.nodes.new('ShaderNodeMixShader'); n.links.new(fr.outputs[0], mx.inputs[0]); n.links.new(t.outputs[0], mx.inputs[1]); n.links.new(gl.outputs[0], mx.inputs[2]); n.links.new(mx.outputs[0], n.nodes['Material Output'].inputs[0])
    E = {DRL: ((1, 1, 1), 5), BULB: ((1, 1, 1), 2), TAIL: ((1, .02, .01), 3), AMBIENT: ((.6, .8, 1), 3), SCREEN: ((.1, .25, .4), .5)}.get(k)
    if E: I['Emission Color'].default_value = (*E[0], 1); I['Emission Strength'].default_value = E[1]
    return m
ks = np.unique(M)
for k in ks: me.materials.append(mat(int(k)))
me.polygons.foreach_set('material_index', np.searchsorted(ks, M).astype(np.int32)); me.update()
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; n = w.node_tree; hdr = os.path.join(D, '..', '..', 'scans', 'skies', 'kloofendal_overcast_puresky.hdr'); bg = n.nodes['Background']; studio = not (set(views) & {'in'}) and 'NS_SKY' not in os.environ
if os.path.exists(hdr): e = n.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(hdr); n.links.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .8
bpy.ops.mesh.primitive_plane_add(size=60); f = bpy.context.object; m = bpy.data.materials.new('floor'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.35, .35, .35, 1); f.data.materials.append(m)
for x in (-1.1, 1.1): # two long lamps overhead draw the highlights that show whether a surface is smooth
    l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size = .35; l.size_y = 7; l.energy = 160; o = bpy.data.objects.new('l', l); o.location = (x * 1.6, 0, 3.6); o.rotation_euler = (0, math.atan2(x * 1.6, 3), 0); sc.collection.objects.link(o)
if set(views) & {'in', 'inb', 'eye'}:
    l = bpy.data.lights.new('i', 'AREA'); l.size = .7; l.energy = 9; o = bpy.data.objects.new('i', l); o.location = (0, .2, 1.24); sc.collection.objects.link(o)
sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices(); [setattr(d, 'use', True) for d in pr.devices]; sc.cycles.device = 'GPU'; sc.cycles.samples = int(os.environ.get('NS_SAMPLES', 12)); sc.cycles.use_denoising = True; sc.render.use_persistent_data = True; sc.view_settings.view_transform = 'AgX'
ld = np.array([o for o in P]); h = ld[:, 2].max()
for i, v in enumerate(views):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); sc.camera = o; ortho = {'side': ((-9, 0, .72), (0, 0, .72), 5.0), 'front': ((0, -9, .72), (0, 0, .72), 2.6), 'rear': ((0, 9, .72), (0, 0, .72), 2.6), 'top': ((0, 0, 9), (0, 0, 0), 5.0)}
    if v in ortho:
        p, t, z = ortho[v]; c.type = 'ORTHO'; c.ortho_scale = z; d = Vector(t) - Vector(p); o.rotation_euler = d.to_track_quat('-Z', 'Y' if v != 'top' else 'Y').to_euler() if v != 'top' else (0, 0, math.pi / 2); W, H = (1500, 640) if v in ('side', 'top') else (1000, 640)
        f.hide_render = v in ('front', 'rear', 'side')
    else:
        q = {'f34': (-3.6, 1.35, 4.6, 0, .55, .25, 50), 'r34': (-3.4, 1.6, -4.7, 0, .6, -.2, 50), 'f34l': (-2.2, .7, 4.0, -.35, .5, 1.3, 50), 'in': (0, 1.10, -.80, 0, .78, .7, 17), 'eye': (mod.C.x if hasattr(mod, 'C') else 0, 1.09, -.37, .2, .85, .7, 18), 'inb': (0, 1.15, .35, 0, .6, -.7, 16)}.get(v) or tuple(float(k) for k in v.split(',')); p = (q[0], -q[2], q[1]); t = (q[3], -q[5], q[4]); c.lens = q[6]; c.clip_start = .02; o.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); W, H = 1400, 800; f.hide_render = False
    o.location = p; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.resolution_percentage = int(os.environ.get('NS_SCALE', 70)); sc.render.filepath = os.path.abspath(out if len(views) == 1 else out[:-4] + '_' + (v if ',' not in v else str(i)) + '.png'); bpy.ops.render.render(write_still=True)
