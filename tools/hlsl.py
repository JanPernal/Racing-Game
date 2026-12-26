#!/usr/bin/env python3
"""Turns the Metal shaders into the DirectX 12 shaders of the Windows version.
    python3 tools/hlsl.py out/game.hlsl out/game.txt
The first file holds every entry point; the second tells the renderer, for each of them, its stage and which texture slots it writes.
Both versions of the game are drawn by the same source: change shaders/*.metal, never the output.

Slots keep their Metal numbers. Textures that are read become t0 to t31, those that are written u0 to u31; buffers go to t/u in space1, small constants to b."""
import re, sys, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
FILES = ['1_common', '2_bake', '3_raster', '4_light', '5_post']
TOK = re.compile(r'//[^\n]*|/\*.*?\*/|\s+|[A-Za-z_]\w*|(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?[a-zA-Z]*|::|&&|\|\||<<=?|>>=?|[-+*/%&|^=!<>]=|\+\+|--|.', re.S)
VEC = re.compile(r'(?:float|int|uint|bool)[234]$')
TYPES = {'half': 'float', 'half2': 'float2', 'half3': 'float3', 'half4': 'float4', 'ushort': 'uint', 'LightCell': 'uint', 'packed_float3': 'float3', 'pfloat3': 'float3', 'instance_acceleration_structure': 'RaytracingAccelerationStructure'}
NAMES = {'mix': 'lerp', 'fract': 'frac', 'dfdx': 'ddx', 'dfdy': 'ddy', 'discard_fragment': 'DISCARD', 'level': 'mkLod', 'gradient2d': 'mkGrad', 'select': 'mselect', 'unpack_unorm4x8_to_float': 'unpack4x8', 'unpack_unorm4x8_to_half': 'unpack4x8', 'M_PI_F': '3.14159265358979',
         'line': 'line_', 'in': 'in_', 'out': 'out_', 'sample': 'sample_', 'point': 'point_', 'linear': 'linear_', 'pass': 'pass_', 'triangle': 'triangle_', 'texture': 'texture_', 'matrix': 'matrix_', 'vector': 'vector_', 'string': 'string_', 'lit': 'lit_', 'dst': 'dst_'}
OVERRIDE = {'traceClosest', 'occluded', 'dropTo', 'cellAt'}  # written by hand in PRELUDE
SCENE = {}  # member of Scene -> name of the global

def toks(s): return [t for t in TOK.findall(s) if not t.startswith('//') and not t.startswith('/*')]
def blank(t): return t.isspace()
def nxt(t, i, d=1):
    i += d
    while 0 <= i < len(t) and blank(t[i]): i += d
    return i
def close(t, i):  # index of the bracket that closes the one at i
    o = t[i]; c = {'(': ')', '{': '}', '[': ']', '<': '>'}[o]; n = 0; was = []  # was: the depth at each open #if, because every branch of it starts from there
    for k in range(i, len(t)):
        if t[k] == '#':
            if t[k + 1].startswith('if'): was.append(n)
            elif t[k + 1] in ('else', 'elif'): n = was[-1]
            elif t[k + 1] == 'endif': was.pop()
        if t[k] == o: n += 1
        elif t[k] == c:
            n -= 1
            if n == 0: return k
    raise SystemExit('unbalanced ' + ''.join(t[i:i + 60]))
def split(t):  # at commas outside brackets
    r, d, cur, tex = [], 0, [], False
    for x in t:
        if x in '([{': d += 1
        elif x in ')]}': d -= 1
        elif re.match(r'texture\w+$|depth2d$', x): tex = True
        elif tex and x == '<': d += 1
        elif tex and x == '>': d -= 1; tex = False
        if x == ',' and d == 0: r.append(cur); cur = []
        else: cur.append(x)
    if ''.join(cur).strip(): r.append(cur)
    return r

def texture(kind, args):
    n = {'texture2d': 'Texture2D', 'texture2d_array': 'Texture2DArray', 'texture3d': 'Texture3D', 'depth2d': 'Texture2D'}[kind]
    return ('RW' if 'write' in args else '') + n + ('<float>' if kind == 'depth2d' else '<float4>')

class Fn: pass
FN = {}  # name -> list of kept argument positions, for calls

def param(p):
    """One parameter: (HLSL type, name, attribute, attribute's number, is it a reference that may be written)."""
    s = ''.join(p); m = re.search(r'\[\[(\w+)(?:\((\d+)\))?[^\]]*\]\]', s); attr, num = (m[1], m[2]) if m else (None, None); s = re.sub(r'\[\[.*?\]\]', '', s).strip()
    name = re.search(r'(\w+)$', s)[1]; ty = s[:-len(name)].strip(); tm = re.match(r'(texture\w+|depth2d)<(.*)>$', ty)
    if tm: return texture(tm[1], tm[2]), name, attr, num, False
    ptr = '*' in ty; ref = '&' in ty; const = 'const' in ty.split() or 'constant' in ty.split(); dev = 'device' in ty.split()
    base = [w for w in re.sub(r'[&*]', ' ', ty).split() if w not in ('const', 'constant', 'thread', 'device')][0]; base = 'uint' if base == 'LightCell' else TYPES.get(base, base)
    if attr == 'buffer':
        if base == 'RaytracingAccelerationStructure': return base, name, attr, num, False
        if ptr or dev: return ('RWStructuredBuffer<%s>' if not const else 'StructuredBuffer<%s>') % base, name, attr, num, False
        return 'cb:' + base, name, attr, num, False
    return base, name, attr, num, ref and not const

def body(t, env, frag):
    """Tokens of a function body or initialiser to HLSL. env: names to replace."""
    t = list(t); o = []; i = 0
    while i < len(t):
        x = t[i]; p = nxt(t, i, -1); prev = t[p] if p >= 0 else ''; n = nxt(t, i); nx = t[n] if n < len(t) else ''
        if x == 'SCENE' and nx == ';': i = n + 1; continue
        if x == '(' and ''.join(t[i:i + 3]) == '(void)': 
            while t[i] != ';': i += 1
            i += 1; continue
        if x in ('thread', 'device', 'inline', 'static') or (x == '&' and prev in env['types'] and t[nxt(t, p, -1)] == 'device'): i += 1; continue
        if x in ('constexpr', 'constant'): o.append('static const'); i += 1; continue
        if x == 'const' and nx in ('float', 'uint', 'int', 'float2', 'float3', 'int2', 'uint2') and re.match(r'\s*\w+\s+\w+\s*\[', ''.join(t[i + 1:i + 8])): o.append('static const' if not env.get('dyn') else 'const'); i += 1; continue
        if x == 'constexpr sampler': pass
        if x == 'as_type':
            e = close(t, n); ty = ''.join(t[n + 1:e]); o.append({'short2': 'asShort2', 'half2': 'asHalf2', 'uint': 'asuint', 'float': 'asfloat'}[ty]); i = e + 1; continue
        if prev == 'S' and x == '.' and env.get('scene'): i += 1; continue
        if x == 'S' and nx == '.' and env.get('scene'):  # S.member
            m = nxt(t, n); o.append(SCENE[t[m]]); i = m + 1; continue
        if re.match(r'[A-Za-z_]', x) and prev != '.':
            if x == 'gradient2d' and re.match(r'\s+\w+\(', ''.join(t[i + 1:i + 4])):  # gradient2d G(a, b);
                m = nxt(t, i); e = close(t, m + 1); assert t[m] == 'G' and t[nxt(t, e)] == ';', 'one gradient2d a statement, and call it G'; o += ['Grad ', t[m], ' = mkGrad(', body(t[m + 2:e], env, frag), ')']; i = e + 1; continue
            if x in FN and nx == '(':
                e = close(t, n); a = split(t[n + 1:e]); keep = FN[x]; a = [a[k] for k in keep if k < len(a)] if len(a) == env['argc'][x] else a
                o += [x, '(', ', '.join(body(q, env, frag).strip() for q in a), ')']; i = e + 1; continue
            if VEC.match(TYPES.get(x, x)) and nx == '(':
                e = close(t, n); a = split(t[n + 1:e]); inner = [body(q, env, frag).strip() for q in a]; ty = TYPES.get(x, x)
                o.append('((%s)(%s))' % (ty, inner[0]) if len(a) == 1 else '%s(%s)' % (ty, ', '.join(inner))); i = e + 1; continue
            x = env['map'].get(x) or TYPES.get(x) or NAMES.get(x, x)
            if x == 'float' and nx == '(': pass
            o.append(x); i += 1; continue
        if x == '.' and nx in ('sample', 'read', 'write', 'get_width', 'get_height'):
            m = nxt(t, n); e = close(t, m); a = [body(q, env, frag).strip() for q in split(t[m + 1:e])]
            k = len(o) - 1  # the texture is the last name written
            while blank(o[k]): k -= 1
            tex = o[k]; del o[k:]
            if nx == 'sample':
                if not re.search(r'mkLod|mkGrad|^G$', a[-1]): o.append(('tAuto(%s, %s)' if frag else 'tSample(%s, %s, mkLod(0))') % (tex, ', '.join(a)))
                else: o.append('tSample(%s, %s)' % (tex, ', '.join(a)))
            elif nx == 'read': o.append('tRead(%s, %s)' % (tex, ', '.join(a)))
            elif nx == 'write': o.append('%s[%s] = (float4)(%s)' % (tex, a[1] if len(a) == 2 else 'uint3(%s, %s)' % (a[1], a[2]), a[0]))
            else: o.append('tSize(%s).%s' % (tex, 'x' if nx == 'get_width' else 'y'))
            i = e + 1; continue
        o.append(x); i += 1
    return ''.join(o)

SEM = {'thread_position_in_grid': 'SV_DispatchThreadID', 'vertex_id': 'SV_VertexID', 'instance_id': 'SV_InstanceID'}
PRELUDE = r'''
struct Lod { float v; }; struct Grad { float2 x, y; };
Lod mkLod(float v) { Lod l; l.v = v; return l; } Grad mkGrad(float2 x, float2 y) { Grad g; g.x = x; g.y = y; return g; }
#define mselect(a, b, c) select(c, b, a)
#define DISCARD() discard
#define MUL(M, v) mul(v, M)
#define CELL_N(c) (g_cells[(c)] & 0xffff)
#define CELL_I(c, i) ((g_cells[(c) + (((i) + 1) >> 1)] >> ((((i) + 1) & 1) * 16)) & 0xffff)
float4 tSample(Texture2D<float4> t, SamplerState s, float2 u, Lod l) { return t.SampleLevel(s, u, l.v); }
float4 tSample(Texture2D<float4> t, SamplerState s, float2 u, Grad g) { return t.SampleGrad(s, u, g.x, g.y); }
float4 tSample(Texture2DArray<float4> t, SamplerState s, float2 u, uint k, Lod l) { return t.SampleLevel(s, float3(u, k), l.v); }
float4 tSample(Texture2DArray<float4> t, SamplerState s, float2 u, uint k, Grad g) { return t.SampleGrad(s, float3(u, k), g.x, g.y); }
float4 tSample(Texture3D<float4> t, SamplerState s, float3 u, Lod l) { return t.SampleLevel(s, u, l.v); }
float4 tAuto(Texture2D<float4> t, SamplerState s, float2 u) { return t.Sample(s, u); }
float4 tAuto(Texture2DArray<float4> t, SamplerState s, float2 u, uint k) { return t.Sample(s, float3(u, k)); }
float4 tRead(Texture2D<float4> t, uint2 p) { return t.Load(int3(p, 0)); }
float4 tRead(RWTexture2D<float4> t, uint2 p) { return t[p]; }
float4 tRead(Texture3D<float4> t, uint3 p) { return t.Load(int4(p, 0)); }
float tRead(Texture2D<float> t, uint2 p) { return t.Load(int3(p, 0)); }
uint2 tSize(Texture2D<float4> t) { uint2 s; t.GetDimensions(s.x, s.y); return s; }
uint2 tSize(RWTexture2D<float4> t) { uint2 s; t.GetDimensions(s.x, s.y); return s; }
uint2 tSize(RWTexture2DArray<float4> t) { uint3 s; t.GetDimensions(s.x, s.y, s.z); return s.xy; }
int2 asShort2(uint p) { return int2(int(p << 16) >> 16, int(p) >> 16); }
float2 asHalf2(uint p) { return float2(f16tof32(p & 0xffff), f16tof32(p >> 16)); }
float4 unpack4x8(uint p) { return float4(p & 255, (p >> 8) & 255, (p >> 16) & 255, p >> 24) / 255.0; }
cbuffer Draw : register(b9) { uint4 g_draw; } // compute: size of the grid; vertex: first instance and first vertex, which DirectX leaves out of its counters
'''
RAYS = r'''
// The same three questions the Metal version asks of its acceleration structure, as inline rays (DirectX Raytracing 1.1).
Hit traceClosest(float3 o, float3 d, float tmin, float tmax) {
  RayDesc r; r.Origin = o; r.Direction = d; r.TMin = tmin; r.TMax = tmax; RayQuery<RAY_FLAG_FORCE_OPAQUE | RAY_FLAG_SKIP_PROCEDURAL_PRIMITIVES> q; q.TraceRayInline(g_tlas, 0, 255, r); q.Proceed();
  Hit h; h.hit = q.CommittedStatus() == COMMITTED_TRIANGLE_HIT; h.t = 0; h.inst = 0; h.prim = 0; h.bc = 0; if (h.hit) { h.t = q.CommittedRayT(); h.inst = q.CommittedInstanceID(); h.prim = q.CommittedPrimitiveIndex(); h.bc = q.CommittedTriangleBarycentrics(); } return h; }
bool occluded(float3 o, float3 d, float tmin, float tmax) {
  RayDesc r; r.Origin = o; r.Direction = d; r.TMin = tmin; r.TMax = tmax; RayQuery<RAY_FLAG_FORCE_OPAQUE | RAY_FLAG_SKIP_PROCEDURAL_PRIMITIVES | RAY_FLAG_ACCEPT_FIRST_HIT_AND_END_SEARCH> q; q.TraceRayInline(g_tlas, 0, 255, r); q.Proceed(); return q.CommittedStatus() == COMMITTED_TRIANGLE_HIT; }
float dropTo(float3 o, float tmax) {
  RayDesc r; r.Origin = o; r.Direction = float3(0, -1, 0); r.TMin = 0; r.TMax = tmax; RayQuery<RAY_FLAG_FORCE_OPAQUE | RAY_FLAG_SKIP_PROCEDURAL_PRIMITIVES> q; q.TraceRayInline(g_tlas, 0, 1, r); q.Proceed(); return q.CommittedStatus() == COMMITTED_TRIANGLE_HIT ? q.CommittedRayT() : -1; }
'''
CELLAT = 'uint cellAt(float3 P) { int2 c = clamp(int2((P.xz - float2(WORLD_MIN_X, WORLD_MIN_Z)) / LIGHT_CELL), (int2)0, int2(LIGHT_GRID_W - 1, LIGHT_GRID_H - 1)); return uint(c.y * LIGHT_GRID_W + c.x) * 12; }\n'

def shared():
    s = open(os.path.join(ROOT, 'src/shared.h'), encoding='utf-8').read(); s = re.sub(r'//[^\n]*', '', s); s = s.replace('#pragma once', '')
    s = re.sub(r'#if defined\(__METAL_VERSION__\).*?#endif', '', s, count=1, flags=re.S); s = re.sub(r'#ifdef __METAL_VERSION__.*?#else.*?#endif', '', s, flags=re.S)
    def enum(m): return 'static const uint ' + ', '.join('%s = %d' % (n.strip(), i) for i, n in enumerate(x for x in m[1].split(',') if x.strip())) + ';'
    s = re.sub(r'enum \w+ : uint \{(.*?)\};', enum, s, flags=re.S)
    for a, b in [('vector_float', 'float'), ('vector_uint', 'uint'), ('matrix_float4x4', 'row_major float4x4'), ('pfloat3', 'float3')]: s = s.replace(a, b)
    s = re.sub(r'(\d\.\d*)f\b', r'\1', s); s = re.sub(r'\bint\(([A-Z_]+ / [A-Z_]+)\)', r'(int(\1))', s); return re.sub(r'\n\s*\n+', '\n', s)

def struct(t, name, sem):
    """Fields of a struct; with sem the [[attributes]] become semantics."""
    s = ''.join(t); out = []; k = 0
    for f in [x.strip() for x in s.split(';') if x.strip()]:
        m = re.search(r'\[\[(\w+)(?:\((\d+)\))?(.*?)\]\]', f); f = re.sub(r'\s*\[\[.*?\]\]', '', f); ty, rest = f.split(None, 1); ty = TYPES.get(ty, ty)
        if not sem: out.append('%s %s;' % (ty, rest)); continue
        a = m[1] if m else ''
        if a == 'position': out.append('%s%s %s : SV_Position;' % ('precise ' if 'invariant' in m[3] else '', ty, rest))
        elif a == 'color': out.append('%s %s : SV_Target%s;' % (ty, rest, m[2]))
        else: out.append('%s%s %s : V%d;' % ('nointerpolation ' if a == 'flat' or ty == 'uint' else '', ty, rest, k)); k += 1
    return 'struct %s { %s };\n' % (name, ' '.join(out))

SAMPLERS = []
def sampler(name, spec): SAMPLERS.append((name, spec)); return ''

def main(out, info):
    src = ''.join(open(os.path.join(ROOT, 'shaders', f + '.metal'), encoding='utf-8').read() + '\n' for f in FILES)
    src = re.sub(r'/\*.*?\*/', '', re.sub(r'//[^\n]*', '', src), flags=re.S)
    m = re.search(r'#define SCENE_PARAMS(.*?)\n#define SCENE [^\n]*\n', src, re.S); sceneParams = m[1].replace('\\\n', ' '); src = src.replace(m[0], '')
    gb = re.search(r'#define GB_PARAMS ([^\n]*)\n', src); src = src.replace(gb[0], '')
    src = re.sub(r'struct Scene \{.*?\n\};\n', '', src, count=1, flags=re.S); src = re.sub(r'#define (MUL|CELL_N|CELL_I)\([^\n]*\n', '', src)
    src = src.replace('i.pos.w', '(1 / i.pos.w)') # in a pixel shader Metal gives 1/w here, DirectX w
    src = src.replace('SCENE_PARAMS', sceneParams.strip()).replace('GB_PARAMS', gb[1].strip())
    # samplers written inside functions move out
    def sam(m): name = m[1] if m[1] != 's' else 'sClouds'; SAMPLERS.append((name, m[2])); return ''
    src = re.sub(r'constexpr sampler (\w+)\((.*?)\);\n', lambda m: sam(m), src); src = re.sub(r'constexpr sampler (\w+)\(((?:[^()]|\([^()]*\))*)\);', lambda m: sam(m), src); src = src.replace('.clouds.sample(s,', '.clouds.sample(sClouds,')
    glob = []; order = []
    for p in split(toks(sceneParams)):
        ty, name, attr, num, _ = param(p); SCENE[name] = 'g_' + name; order.append(name)
        if ty.startswith('cb:'): glob.append('cbuffer FrameCB : register(b0) { Frame g_F; }')
        elif name == 'cells': glob.append('StructuredBuffer<uint> g_cells : register(t%s, space1);' % num)
        else: glob.append('%s g_%s : register(t%s%s);' % (ty, name, num, ', space1' if attr == 'buffer' else ''))
    t = toks(src); types = set(re.findall(r'struct (\w+)', src)) | {'Vertex', 'Instance', 'StaticInst', 'Light', 'LightCell', 'BakeJob', 'UIVert'}; types |= {'float', 'uint', 'int', 'float2', 'float3', 'float4', 'packed_float3', 'float3x3'}
    # first pass: functions and which of their arguments vanish
    items = []; i = 0; argc = {}
    while i < len(t):
        if blank(t[i]): items.append(('raw', t[i])); i += 1; continue
        if t[i] == '#':
            e = i
            while e < len(t) and '\n' not in t[e]: e += 1
            items.append(('pp', t[i:e])); i = e; continue
        # up to ; or a body
        k = i
        while t[k] not in (';', '{', '('): k += 1
        if t[k] == '(' and '=' not in t[i:k]:
            e = close(t, k); b = nxt(t, e)
            if t[b] == ';': i = b + 1; continue  # a declaration ahead of the function itself
            be = close(t, b); f = Fn(); f.name = t[nxt(t, k, -1)]; f.head = [x for x in t[i:nxt(t, k, -1)] if not blank(x) and x not in ('inline', 'static')]; f.params = [param(p) for p in split(t[k + 1:e])]; f.body = t[b:be + 1]; f.stage = {'kernel': 'cs', 'vertex': 'vs', 'fragment': 'ps'}.get(f.head[0])
            drop = lambda p: p[0] in ('Scene',) or (p[0] == 'Frame' and not f.stage) or p[0] == 'RaytracingAccelerationStructure'
            FN[f.name] = [n for n, p in enumerate(f.params) if not drop(p)]; argc[f.name] = len(f.params); items.append(('fn', f)); i = be + 1; continue
        d = 0; e = i
        while not (t[e] == ';' and d == 0): d += t[e] in '{(['; d -= t[e] in '})]'; e += 1
        items.append(('decl', t[i:e + 1])); i = e + 1
    o = ['// Written by tools/hlsl.py from shaders/*.metal. Do not edit.\n', shared(), PRELUDE]; res = []; meta = []
    o += [g + '\n' for g in glob]; later = []
    frag = {'atlas'}; done = False; code = []
    # does a function (or anything it calls) use automatic mip levels: only fragment entries do
    for kind, x in items:
        if kind == 'raw': code.append(x); continue
        base = {'types': types, 'argc': argc, 'map': {}}
        if kind == 'pp': code.append(body(x, {**base, 'scene': True}, False)); continue
        if kind == 'decl':
            s = [y for y in x if not blank(y)]
            if s[0] == 'struct': b = x.index('{'); code.append(struct(x[b + 1:close(x, b)], s[1], re.search(r'\[\[', ''.join(x))))
            else: code.append(body(x, base, False))
            if s[0] == 'struct' and s[1] == 'Hit': code.append(RAYS + CELLAT)
            continue
        f = x
        if f.name in OVERRIDE: continue
        env = {**base, 'scene': any(p[0] == 'Scene' for p in f.params) or bool(f.stage), 'dyn': False}; mp = {}; args = []
        ret = ' '.join(TYPES.get(h, h) for h in f.head if h not in ('kernel', 'vertex', 'fragment')); pre = ''; attr = ''
        for ty, name, at, num, ref in f.params:
            if f.stage and at in ('buffer', 'texture'):
                if SCENE.get(name) and (ty, num) == next(((q[0], q[3]) for q in map(param, split(toks(sceneParams))) if q[1] == name), None): mp[name] = SCENE[name]; continue
                g = f.name + '_' + name; mp[name] = g
                if ty.startswith('cb:'): code.append('cbuffer %s_cb : register(b%s) { %s %s; }\n' % (g, num, ty[3:], g))
                else:
                    w = ty.startswith('RW'); code.append('%s %s : register(%s%s%s);\n' % (ty, g, 'u' if w else 't', num, ', space1' if at == 'buffer' else ''))
                    if ty.startswith('RWStructured'): mp[name] = g + '[0]'
                    if ty.startswith('Structured') and name == 'E': mp[name] = g + '[0]'
                    if w and at == 'texture': f.w = getattr(f, 'w', []) + [num]
                continue
            nm = NAMES.get(name, name)
            if ty in ('Scene', 'RaytracingAccelerationStructure'): mp[name] = 'g_tlas'; continue
            if ty == 'Frame': mp[name] = 'g_F'; continue
            if at == 'stage_in': args.append('%s %s' % (ty, nm))
            elif at: args.append('%s %s : %s' % ('uint3' if at == 'thread_position_in_grid' else ty, nm + '_' if at in SEM else nm, SEM[at])); pre += (' if (any(%s_ >= g_draw.xyz)) return;' % nm if f.stage == 'cs' else '') + ' %s %s = %s_%s;' % (ty, nm, nm, '.xy' if ty == 'uint2' and at == 'thread_position_in_grid' else ' + g_draw.x' if at == 'instance_id' else ' + g_draw.y' if at == 'vertex_id' else '')
            else: args.append('%s%s %s' % ('inout ' if ref else '', ty, nm))
        env['map'] = mp; b = body(f.body, env, f.stage == 'ps')
        if f.stage == 'cs': attr = '[numthreads(8, 8, 1)]\n' if pre else '[numthreads(1, 1, 1)]\n'
        sem = ' : SV_Target' if f.stage == 'ps' and ret == 'float4' else ''
        code.append('%s%s %s(%s)%s {%s%s' % (attr, ret, f.name, ', '.join(args), sem, pre, b[1:]))
        if f.stage: meta.append('%s %s %s' % (f.name, f.stage, ','.join(getattr(f, 'w', [])) or '-'))
    names = []
    for k, (n, spec) in enumerate(SAMPLERS): o.append('SamplerState %s : register(s%d);\n' % (n, k)); names.append('sampler %s %d %s' % (n, k, spec.replace(' ', '')))
    open(out, 'w', encoding='utf-8', newline='\n').write(''.join(o + code)); open(info, 'w', encoding='utf-8', newline='\n').write('\n'.join(meta + names) + '\n')
main(*sys.argv[1:3])
