// The basic look, for Windows (Direct3D 11, shader model 5): sun and shadows, lamps, sky, haze, simplified materials. No ray tracing.
// Material numbers and picture layers are those of src/shared.h; the program passes them in as macros. The words in capitals (GRAD, LEVEL, INOUT ...) are macros too.
cbuffer Frame : register(b0) {
  float4x4 viewProj, shadowProj[3];
  float4 cam, camRight, camUp, camFwd;  // w: time, tan of half the width, tan of half the height, height of the picture in pixels
  float4 sun, key, keyCol, cloudCol;    // as in shared.h
  float4 weather, gradeLo, gradeHi, gradeMid;  // gradeMid.w: the dashcam look
  float4 world;    // x0, z0, metres per lamp cell, cells per row
  float4 misc;     // moving lamps, brightness, rain, shadows on
  float4 screen;   // interface size, fade, bloom
  float4 speed;    // the camera's own movement, metres per second, w: film grain
};
struct Lamp { float4 at, colour, dir; }; // w: radius, cosine of the cone (-1 or less: all round), size
struct Part { float4 at, vel, colour, more; }; // w: size, life; more: kind, longest life
struct Mark { float2 pos, uv; float4 colour, p; };
Texture2DArray texA : register(t0);
Texture2DArray texN : register(t1);
Texture2D signs : register(t2);
Texture2DArray shadowMap : register(t3);
Texture2D image : register(t4);
Texture2D letters : register(t5);
Texture2D mapPic : register(t6);
StructuredBuffer<Lamp> lamps : register(t8);
StructuredBuffer<uint> cells : register(t9);
StructuredBuffer<Lamp> moving : register(t10);
StructuredBuffer<Part> parts : register(t11);
StructuredBuffer<Mark> marks : register(t12);
SamplerState sWrap : register(s0);
SamplerState sEdge : register(s1);
SamplerComparisonState sShadow : register(s2);
struct VIn { float3 pos : POSITION; float2 normal : NORMAL; float2 uv : TEXCOORD0; uint mat : TEXCOORD1; float4 colour : COLOR0; float4 m0 : INST0; float4 m1 : INST1; float4 m2 : INST2; float4 tint : INST3; float4 extra : INST4; };
struct VOut { float4 pos : SV_Position; float3 wp : TEXCOORD0; float3 lp : TEXCOORD1; float3 n : TEXCOORD2; float3 ln : TEXCOORD3; float2 uv : TEXCOORD4; float4 colour : TEXCOORD5; nointerpolation float4 tint : TEXCOORD6; nointerpolation float4 extra : TEXCOORD7; nointerpolation uint mat : TEXCOORD8; };
struct POut { float4 pos : SV_Position; float2 uv : TEXCOORD0; float4 colour : TEXCOORD1; nointerpolation float4 p : TEXCOORD2; };
//--- functions
float sq(float x) { return x * x; }
float lum(float3 c) { return dot(c, float3(.2126, .7152, .0722)); }
uint pcg(uint v) { uint s = v * 747796405u + 2891336453u; uint w = ((s >> ((s >> 28u) + 4u)) ^ s) * 277803737u; return (w >> 22u) ^ w; }
float h11(uint n) { return float(pcg(n) >> 8u) / 16777216.0; }
float h21(float2 p, uint seed) { return h11((uint(int(p.x)) * 73856093u) ^ (uint(int(p.y)) * 19349663u) ^ (seed * 83492791u)); }
float3 octDec(float2 e) { float3 n = float3(e.x, 1.0 - abs(e.x) - abs(e.y), e.y); if (n.y < 0.0) { float2 k = 1.0 - abs(n.zx); n.x = n.x >= 0.0 ? k.x : -k.x; n.z = e.y >= 0.0 ? k.y : -k.y; } return normalize(n); }
float aaStep(float e, float x, float w) { return saturate((x - e) / max(w, .00001) + .5); }
float aaBox(float x, float a, float b, float w) { return saturate(aaStep(a, x, w) - aaStep(b, x, w)); }
float stripes(float x, float p, float a, float b, float w) { float t = x / p, h = max(w / p, .0014) * .5, u = t - h, v = t + h, A = a / p, B = b / p; float fu = floor(u) * (B - A) + clamp(frac(u) - A, 0.0, B - A), fv = floor(v) * (B - A) + clamp(frac(v) - A, 0.0, B - A); return saturate((fv - fu) / (2.0 * h)); }
float noise1(float2 uv, float lod) { return LEVEL(texA, uv, L_NOISE, lod).r; }
float2 noise2(float2 uv, float lod) { return LEVEL(texA, uv, L_NOISE, lod).gb; }

float cloudAt(float2 uv) { float t = cam.w * .004; float n = noise1(uv * .035 + float2(t, t), 0.0) * .65 + noise1(uv * .11 - float2(t, t) * 1.7, 0.0) * .35; float c0 = .72 - .42 * weather.w; return smoothstep(c0, c0 + .30, n); }
float3 skyClear(float3 d) { // daytime sky without clouds
  float h = max(d.y, 0.0), up = saturate(sun.y * 2.2 + .10), low = saturate(1.0 - abs(sun.y) * 4.0), mu = saturate(dot(d, sun.xyz)); float3 zenith = float3(.30, .66, 1.55) * (.10 + .90 * up), rim = lerp(float3(1.30, 1.60, 1.90) * (.12 + .88 * up), float3(1.75, .95, .55) * .8, low * (.35 + .65 * pow(saturate(dot(d.xz, sun.xz) * .5 + .5), 2.0)));
  return (lerp(rim, zenith, 1.0 - exp(-h * 4.2)) + cloudCol.rgb * (.022 * pow(mu, 8.0) + .10 * pow(mu, 200.0))) * sun.w * smoothstep(-.24, .02, sun.y); }
float3 skyNight(float3 d) { float h = max(d.y, 0.0); float3 c = lerp(float3(.070, .090, .165), float3(.010, .024, .066), pow(h, .45)); return (c + float3(.19, .095, .07) * exp(-h * 9.0) + float3(.55, .60, .85) * weather.z) * .85 * cloudCol.w; }
float3 skyAt(float3 d, bool detail) {
  float h = max(d.y, 0.0), grey = smoothstep(.62, 1.0, weather.w); float3 air = skyClear(d), night = skyNight(d); float cl = .5 * smoothstep(.2, .8, weather.w); if (detail) cl = cloudAt(d.xz / (h + .12)) * smoothstep(0.0, .14, h);
  float3 lit = cloudCol.rgb * (.055 + .10 * pow(saturate(dot(d, sun.xyz)), 6.0)) + skyClear(float3(0.0, 1.0, 0.0)) * .55, dull = (lum(air) * .55 + lum(cloudCol.rgb) * .030) * float3(.92, .97, 1.05); float3 c = lerp(lerp(air, lit, cl * .85), dull * (.75 + .35 * h + .30 * cl), grey * .8); c += lerp(night, float3(.060, .055, .085) * cloudCol.w, cl * .7);
  if (detail && cloudCol.w > .3) { float2 q = float2(atan2(d.z, d.x + 1e-6) * 160.0, d.y * 260.0), i = floor(q), f = frac(q) - .5; if (h21(i, 3u) > .985) c += float3(.8, .9, 1.0) * smoothstep(.22, .0, length(f)) * (1.0 - cl) * h * cloudCol.w * 1.2; }
  return c; }
float3 fogColour(float3 d) { return skyAt(normalize(float3(d.x, max(d.y, 0.0) + .045, d.z)), false) * .92; }
// What a car's mirror shows here: sky, an empty road and the headlights of the cars behind, as in the simple mirrors of shaders/3_raster.metal.
float3 glimpse(float3 P, float3 d) {
  float3 c = d.y > 0.0 ? lerp(fogColour(d), skyAt(d, false), smoothstep(0.0, .25, d.y)) : lerp(fogColour(d), .09 * (skyAt(float3(0.0, 1.0, 0.0), false) * .55 + keyCol.rgb * max(key.y, 0.0) / 3.14159), exp(-1.0 * .004 / max(-d.y, .003)));
  uint n = uint(misc.x); for (uint j = 0u; j < n; j++) { Lamp l = moving[j]; float3 o = l.at.xyz - P, f = l.dir.xyz; if (l.colour.b < .1 || dot(f, o) > 0.0 || dot(o, o) < 9.0) continue; float k = dot(o, f) / min(dot(d, f), -.001); if (k < 1.0) continue; float3 q = d * k - o; float x = length(cross(q, float3(0.0, 1.0, 0.0))), w = k * .002 + .01, r = length(float2(x - .62, q.y)); c = lerp(c, c * .15, smoothstep(.90 + w, .90 - w, x) * smoothstep(.62 + w, .62 - w, abs(q.y - .12))); c += float3(.86, .93, 1.0) * ((3.0 + 11.0 * keyCol.w) * smoothstep(.085 + w, .085 - w, r)); }
  return c; }
float fogShare(float y0, float y1, float d) { float a = exp(-max(y0, 0.0) / 900.0), b = exp(-max(y1, 0.0) / 900.0); float k = weather.y < 1.0 ? .55 * weather.y * weather.y : weather.y - .45; return exp(-d * (.00105 * k * (a + b) * .5 + .000055)); }

struct Surf { float3 albedo, emissive, N; float metal, rough, coat, wet; };
struct In { uint mat, param; float2 uv, uvx, uvy; float3 P, L, N, Nl, V, dPx, dPy; float4 col, tint, extra; float fp; };
float4 unroot(float4 c) { return float4(c.rgb * c.rgb, c.a); }
float2 faceUV(float3 P, float3 N) { if (abs(N.y) > .6) return P.xz; float2 T = normalize(float2(N.z, -N.x) + .00001); return float2(dot(P.xz, T), -P.y); }
float2 faceD(float3 d, float3 N) { if (abs(N.y) > .6) return d.xz; float2 T = normalize(float2(N.z, -N.x) + .00001); return float2(dot(d.xz, T), -d.y); }
float4 face(In I, float scale, int layer) { return unroot(GRAD(texA, faceUV(I.P, I.N) * scale, layer, faceD(I.dPx, I.N) * scale, faceD(I.dPy, I.N) * scale)); }
float4 faceN(In I, float scale, int layer) { return GRAD(texN, faceUV(I.P, I.N) * scale, layer, faceD(I.dPx, I.N) * scale, faceD(I.dPy, I.N) * scale); }
float3 bump(float3 N, float2 n, float k) { float3 T = float3(1.0, 0.0, 0.0), B = float3(0.0, 0.0, 1.0); if (abs(N.y) <= .6) { T = normalize(float3(N.z, 0.0, -N.x)); B = float3(0.0, -1.0, 0.0); } return normalize(N + (T * n.x + B * n.y) * k); }
float2 leafAt(float2 uv) { float2 c = floor(uv), p = frac(uv) - .5 + (float2(h21(c, 1u), h21(c, 2u)) - .5) * .12; float a = h21(c, 3u) * 6.28; float2 q = float2(cos(a) * p.x + sin(a) * p.y, cos(a) * p.y - sin(a) * p.x) * 1.12; if (max(abs(q.x), abs(q.y)) > .49) return float2(-1.0, -1.0); uint k = uint(h21(c, 4u) * 8.99); return (float2(float(k % 3u), float(k / 3u)) + q + .5) / 3.0; }
bool leafCut(uint kind, float2 uv, float2 fw) { // true: this point belongs to the leaf
  float ax = abs(uv.x);
  if (kind == 3u && max(fw.x, fw.y) < .7) { float2 q = leafAt(uv); return q.x >= 0.0 && LEVEL(texA, q, L_LEAVES, log2(max(max(fw.x, fw.y) / 3.0 * TEX, 1.0))).a > .45; }
  if (kind == 1u) { float w = pow(saturate(1.0 - uv.y), .65) * min(1.0, .45 + uv.y * 2.2); if (ax > w) return false; if (ax < .03) return true; float s = (uv.y - ax * .30) * 15.0 + (uv.x > 0.0 ? .5 : 0.0), q = ax / max(w, .001), blur = fw.y * 15.0 + fw.x * 5.0; return abs(frac(s) - .5) < .40 - .24 * q * q + saturate(blur * .7 - .22) * .4; }
  if (kind >= 4u) { float y = uv.y, blur = saturate(max(fw.x * 9.0, fw.y * 22.0) - .35), w = 0.0; uint sd = uv.x > 0.0 ? 3u : 7u; float2 g = float2(0.0, 0.0); if (ax < .035 * (1.2 - y) && y < .95) return true;
    if (kind == 4u) { float s = y * 24.0 + ax * 3.4; w = pow(saturate(1.0 - y), .72) * min(1.0, .35 + y * 5.0) * (.62 + .38 * h21(float2(floor(s), 5.0), sd)) * (1.0 - .30 * frac(s) * (1.0 - blur)) + .02; if (y < .10) return false; g = float2(uv.x * 11.0, y * 34.0 + ax * 4.0); }
    else if (kind == 5u) { float2 q = float2(uv.x, (y - .58) / .43); float a = atan2(q.y, q.x) * 2.6, i = floor(a), f = a - i; float n = lerp(h21(float2(i, 9.0), 1u), h21(float2(i + 1.0, 9.0), 1u), f * f * (3.0 - 2.0 * f)); w = length(q) < .74 + .26 * n ? 2.0 : 0.0; g = float2(uv.x * 13.0, y * 15.0); }
    else { float s = y * 7.0, f = frac(s) - .42; if (y < .36) return false; w = (.38 + .60 * h21(float2(floor(s), 21.0), sd)) * sqrt(saturate(1.0 - f * f * 7.0)) * (1.25 - .55 * y); g = float2(uv.x * 13.0, y * 26.0); }
    if (ax > w) return false; return h21(floor(g), 31u) > lerp(.30, .04, blur) || length(frac(g) - .5) > .52; }
  float2 c = floor(uv), p = frac(uv) - .5 + (float2(h21(c, 1u), h21(c, 2u)) - .5) * .22; float a = h21(c, 3u) * 6.28, blur = saturate(max(fw.x, fw.y) * 1.3 - .25); float2 q = float2(cos(a) * p.x + sin(a) * p.y, cos(a) * p.y - sin(a) * p.x);
  if (kind == 2u) return length(q) < lerp(.36, .44, blur); return abs(q.y) < lerp(.19 * (1.0 - 4.8 * q.x * q.x), .3, blur) && abs(q.x) < .45; }

// Building fronts: a grid of windows, some of them lit.
void windows(In I, INOUT(Surf) s) {
  bool office = I.mat == M_OFFICE, shop = I.mat == M_SHOP, far = I.mat == M_SKYLINE; uint seed = I.param & 0xffffu; float2 uv = I.uv; float bay = office ? 3.0 : shop ? 2.7 : far ? 3.4 : 2.9, fl = shop ? 4.4 : far ? 3.7 : 3.5, y0 = shop || far ? 0.0 : 4.4; if (h11(seed) > .6 && !shop) bay *= 1.35;
  float2 c = float2(uv.x / bay, (uv.y - y0) / fl), id = floor(c), f = c - id, fw = float2(I.fp / bay, I.fp / fl); uint cs = pcg(seed * 31u + uint(int(id.x) + 500) * 977u + uint(int(id.y) + 9) * 6151u);
  float4 r = office ? float4(.035, .965, .09, .93) : shop ? float4(.03, .97, .05, .74) : far ? float4(.10, .90, .22, .85) : float4(.14, .86, .10, .72); float w = aaBox(f.x, r.x, r.y, fw.x) * aaBox(f.y, r.z, r.w, fw.y); if (uv.y < y0 - .01) w = 0.0;
  int layer = office || (seed & 1u) == 0u ? L_CONCRETE : L_TILE; float4 ta = face(I, office ? .25 : .9, layer); s.albedo = I.col.rgb * ta.rgb * 1.7 * lerp(.55, 1.0, noise1(float2(uv.x * .11 + h11(seed), uv.y * .018), 1.0) * 1.3); s.rough = ta.a;
  float share = office ? (h11(seed * 7u + uint(int(id.y) + 3)) > .62 ? .66 : .10) : shop ? .86 : far ? .10 + .42 * h11(seed + 77u) : .36; bool lit = shop || h11(cs) < share; float up = saturate((f.y - r.z) / (r.w - r.z)), across = saturate((f.x - r.x) / (r.y - r.x));
  float3 lc = office || far ? (h11(seed + 3u) > .62 ? float3(1.0, .82, .56) : float3(.80, .92, 1.0)) : lerp(float3(1.0, .74, .44), float3(1.0, .9, .72), h11(cs + 1u)); if (!office && h11(cs + 2u) > .94) lc = float3(.45, .65, 1.0);
  float bright = (shop ? 1.15 : 1.0) * (.35 + .9 * h11(cs + 40u)), near = saturate(1.6 - max(fw.x, fw.y) * 5.0), fr = 1.0 - aaBox(across, .025, .975, fw.x * 1.4) * aaBox(up, .03, .97, fw.y * 1.6); fr = max(fr, aaBox(across, .488, .512, fw.x)) * near;
  float drop = h11(cs + 4u) > .42 && !shop ? lerp(1.0, .55 + .25 * sin(uv.x * 38.0), near) : lerp(1.0, .55 + .75 * h21(floor(float2(across * 5.0, up * 4.0)), cs), near * (shop ? .8 : .45)); float on = lerp(lit ? 1.0 : 0.0, share, saturate((max(fw.x, fw.y) - .45) / .5));
  s.emissive = lc * .34 * bright * on * (.55 + .9 * smoothstep(.35, .95, up)) * drop * w * (1.0 - fr) * (far ? 2.4 : 1.0) * lerp(shop ? .40 : .10, 1.0, keyCol.w); float3 pane = float3(.013, .013, .013); s.albedo = lerp(s.albedo, lerp(pane, float3(.32, .32, .31), fr), w); s.rough = lerp(s.rough, lerp(.05, .35, fr), w); }
void glassTower(In I, INOUT(Surf) s) {
  uint style = I.param & 7u, seed = (I.param >> 3u) & 255u, tone = (I.param >> 11u) & 3u; float2 uv = I.uv; float bay = style >= 6u ? 3.0 : 1.5, edge = style == 6u ? .5 : style == 7u ? .3 : .03, y0 = style == 1u ? 1.45 : style == 6u ? .95 : style == 7u ? .45 : style == 5u ? .9 : .85, y1 = style == 6u ? 3.15 : style == 7u ? 3.72 : 4.0; float fp = I.fp, open = stripes(uv.x, bay, edge, bay - edge, fp), pane = stripes(uv.y, 4.0, y0, y1, fp);
  float zone = floor(uv.x / 9.0 + .5 * h11(uint(int(floor(uv.y / 4.0)) + 64))), fy = floor(uv.y / 4.0), q = h21(float2(zone, fy), seed), dark = tone == 3u ? .80 : .28 + .22 * h11(seed + 5u), on = q > dark ? (q > .85 ? 1.0 : .42) : .03; float avg = dark * .03 + (.82 - dark) * .42 + .18 * .94, far = saturate((fp - 1.6) / 3.0); on = lerp(on, max(avg, .1) * 1.5, far);
  float pick = h21(float2(zone, fy), seed + 9u); float3 lc = pick < .60 ? float3(.40, .66, 1.0) : pick < .90 ? float3(.80, .92, 1.0) : float3(1.0, .70, .40); if (tone == 1u) lc = pick < .22 ? float3(.40, .66, 1.0) : pick < .88 ? float3(.80, .92, 1.0) : float3(1.0, .70, .40); lc = lerp(lc, float3(.60, .82, 1.0), far);
  float up = saturate((frac(uv.y / 4.0) * 4.0 - y0) / (y1 - y0)), glass = open * pane, room = lerp(1.0, .72 + .56 * h21(float2(floor(uv.x / 4.5), fy), seed + 21u), saturate(1.5 - fp / 4.0)); s.emissive = lc * on * .46 * (.72 + .5 * up) * room * glass;
  float v = h21(float2(floor(uv.x / bay), fy), seed + 3u); float3 tint = seed % 3u == 0u ? float3(.25, .33, .39) : seed % 3u == 1u ? float3(.21, .31, .30) : float3(.33, .35, .37), frame = I.col.rgb * (style == 1u ? .30 : style >= 6u ? .5 : .10) * (.7 + .5 * noise1(float2(uv.x * .17, uv.y * .035), 2.0));
  s.albedo = lerp(frame, tint * I.col.rgb * (style == 4u ? .42 : 1.0) * (.90 + .20 * v), glass); s.metal = glass * .9; s.rough = lerp(.45, .06, glass);
  if (style == 4u) { float3 nc = seed % 3u == 0u ? float3(.04, .75, 1.0) : seed % 3u == 1u ? float3(1.0, .06, .55) : float3(.42, .14, 1.0); float ln = stripes(uv.y + .055, 4.0, 0.0, .11, fp); s.emissive = s.emissive * (1.0 - ln) * .8 + nc * ln * 6.0; }
  if (style == 3u) { float2 g = float2(uv.x / 6.0 + uv.y / 8.0, uv.x / 6.0 - uv.y / 8.0) * 4.8; float a = max(stripes(g.x + .21, 4.8, 0.0, .42, fp), stripes(g.y + .21, 4.8, 0.0, .42, fp)); s.albedo = lerp(s.albedo, I.col.rgb * .42, a); s.emissive *= 1.0 - a; s.metal *= 1.0 - a; s.rough = lerp(s.rough, .35, a); }
  s.emissive *= lerp(.05, 1.0, keyCol.w); }

float glassAt(uint m, float3 L, float3 n) { // how far a point on car body m lies inside a window; the outlines of carGlass() in src/models.cpp
  float x = abs(L.x), y = L.y, z = -L.z, side = smoothstep(.45, .55, abs(n.x)), dS = -1.0, dF = -1.0, dR = -1.0, front = .02, rear = -.55; bool bar = false;
  if (m == 0u) { if (y < .93) return -1.0; dS = min(min(y - (.952 + .012 * z), 1.208 - .02 * z * z - y), min(.795 - (y - .90) * 1.12 - z, z + 1.50 - (y - .95) * 1.55)); dF = min(min(y - .945, 1.232 - y), .705 - .62 * (y - .95) - x); dR = min(min(y - 1.022, 1.222 - y), .625 - .62 * (y - .95) - x); front = .05; rear = -.70; bar = abs(z + .50 + (y - .95) * .25) < .032; }
  else if (m == 1u) { dS = min(min(y - (.905 + .02 * z), 1.075 - .05 * z * z - y), min(.50 - (y - .95) * 1.9 - z, z + .86 - (y - .90) * 1.9)); dF = min(min(y - .865, 1.098 - y), .665 - .66 * (y - .9) - x); }
  else if (m == 2u) { dS = min(min(y - .995, 1.345 - y), min(.70 - (y - 1.0) * 1.45 - z, z + 1.62 - (y - 1.0) * .30)); dF = min(min(y - .985, 1.372 - y), .705 - .36 * (y - .95) - x); dR = min(min(y - 1.045, 1.315 - y), .640 - .36 * (y - .95) - x); bar = abs(z + .36) < .035 || abs(z + 1.16) < .045; }
  else if (m == 3u) { dS = min(min(y - .995, 1.232 - .03 * z * z - y), min(.52 - (y - 1.0) * 1.35 - z, z + 1.02 - (y - 1.0) * 1.7)); dF = min(min(y - .975, 1.268 - y), .690 - .50 * (y - .95) - x); dR = min(min(y - 1.035, 1.262 - y), .600 - .50 * (y - .95) - x); bar = abs(z + .50) < .022; }
  else { side = smoothstep(.52, .58, abs(n.x)); dS = min(min(y - 1.03, 1.63 - y), min(1.22 - (y - 1.0) * .32 - z, z + 1.50)); dF = min(min(y - 1.02, 1.66 - y), .64 - .08 * (y - 1.0) - x); dR = min(min(y - 1.08, 1.62 - y), .60 - x); front = .8; rear = -1.4; bar = abs(z - .28) < .035 || abs(z + .62) < .03; }
  if (side > .5) return bar ? -1.0 : dS; return z > front ? dF : z < rear ? dR : -1.0; }
void car(In I, INOUT(Surf) s) {
  uint m = I.mat == M_KEIBODY ? 4u : I.param; float x = abs(I.L.x), y = I.L.y, z = -I.L.z, brake = I.tint.w, on = I.extra.x; s.albedo = I.tint.rgb * lerp(.45, 1.7, pow(saturate(dot(I.N, I.V)), 1.6)); s.rough = .36; s.coat = 1.0; float3 red = float3(1.0, .035, .02) * (3.0 + 13.0 * brake) * max(on, .15), white = float3(.90, .96, 1.0) * on;
  if (y < .24 && I.Nl.y < .3) { s.albedo = float3(.012, .012, .012); s.coat = 0.0; s.rough = .6; }
  float gl = glassAt(m, I.L, I.Nl); if (gl > -.022) { s.albedo = float3(.008, .008, .008); s.rough = gl > 0.0 ? .05 : .3; s.coat = 0.0; }
  if (abs(I.Nl.x) > .6 && y < .95 && y > .24 && (abs(z - .70) < .004 + I.fp || abs(z + .50) < .004 + I.fp)) s.albedo *= .35;
  if (m == 0u) { if (z > 1.55 && y > .5 && I.Nl.z < .2 && x > .435 && x < .865) { float lo = .578 + .055 * (x - .42), hi = .640 + .13 * (x - .42); if (y > lo && y < hi) { float r = min(length(float2(x - .565, y - (lo + hi) * .5)), length(float2(x - .705, y - (lo + hi) * .5))); s.albedo = float3(.02, .02, .02); s.emissive = white * (smoothstep(.034, .012, r) * 34.0 + 2.0); } } if (z < -1.98 && I.Nl.z > -.3) { float r = min(length(float2(x - .655, y - .765)), length(float2(x - .455, y - .765))); if (r < .078) { s.albedo = float3(.12, .004, .004); s.emissive = red * (r > .042 ? 1.0 : .2 + brake); } } }
  else if (m == 1u) { if (x > .50 && x < .84 && abs(z - (1.93 - .62 * (x - .50))) < .055 && I.Nl.y > .1 && y > .40) { s.albedo = float3(.02, .02, .02); s.emissive = white * 14.0; } if (z < -1.85 && abs(y - .64) < .022 && x < .74) { s.albedo = float3(.1, .004, .004); s.emissive = red; } }
  else if (m == 2u) { if (z > 1.60 && I.Nl.z < .1 && x > .43 && x < .80) { float lo = .600 + .10 * (x - .43); if (y > lo && y < lo + .105) { s.albedo = float3(.02, .02, .02); s.emissive = white * (4.0 + 20.0 * smoothstep(.045, .02, min(length(float2(x - .53, y - lo - .05)), length(float2(x - .66, y - lo - .05))))); } } if (z < -1.7 && I.Nl.z > -.4 && x > .54 && x < .80 && y > .80 && y < .90) { s.albedo = float3(.1, .004, .004); s.emissive = red; } }
  else if (m == 3u) { if (z > 2.0 && I.Nl.z < .5) { float r = min(length(float2(x - .655, y - .665)), length(float2(x - .490, y - .665))); if (r < .07) { s.albedo = float3(.3, .3, .3); s.emissive = float3(1.0, .93, .80) * on * (.6 + 16.0 * smoothstep(.055, 0.0, r)); } } if (z < -1.9 && I.Nl.z > -.4 && x > .35 && x < .70 && abs(y - .775) < .062) { s.albedo = float3(.12, .004, .004); s.emissive = red; } }
  else { if (z > 1.45 && y > .62 && y < .86 && x > .40 && x < .69) { s.albedo = float3(.45, .45, .45); s.emissive = float3(1.0, .9, .7) * 14.0 * on; } if (z < -1.5 && x > .57 && y > .62 && y < .90) { s.albedo = float3(.12, .01, .006); s.emissive = red * .8; } }
  if (I.extra.y > 2.5) { uint k = uint(I.extra.y + .5) - 2u; if ((k & (I.L.x > 0.0 ? 2u : 1u)) != 0u && s.emissive.x > .01 && x > (m == 4u ? .57 : .60) && !(m == 4u && z < 0.0 && y < .84)) { s.albedo = float3(.5, .18, .01); s.emissive = float3(1.0, .22, .006) * 5.0; } } } // indicators, as in shaders/1_common.metal

Surf surface(In I) {
  Surf s; s.albedo = I.col.rgb; s.emissive = float3(0.0, 0.0, 0.0); s.N = I.N; s.metal = 0.0; s.rough = .6; s.coat = 0.0; s.wet = 0.0; uint m = I.mat; float glow = float(I.param & 255u) / 8.0, wet = weather.x; float3 P = I.P; bool film = true; float lod = log2(max(I.fp * TEX, 1.0));
  if (m == M_ROAD || m == M_GROUND || m == M_SIDEWALK) {
    bool road = m == M_ROAD, walk = m == M_SIDEWALK; uint type = I.param & 3u, style = I.param >> 10u; bool fast = road && type == 1u; float scale = walk ? 1.0 / 1.8 : fast ? .5 : road && style == 0u ? 1.0 / 3.0 : 1.0 / 2.2; int layer = walk ? L_PAVING : fast ? L_TRACK : road && style == 0u ? L_ASPHALT : L_OLDROAD; float4 a = face(I, scale, layer), n = faceN(I, scale, layer); float big = noise2(P.xz / 41.0, 0.0).x; s.albedo = a.rgb * (.7 + .6 * big); s.rough = a.a; float2 slope = n.xy * 2.0 - 1.0; float rut = 0.0;
    if (walk && abs(I.uv.x - 1.6) < .15) s.albedo = float3(.52, .36, .03) * (.7 + .6 * big);
    if (road) { float hw = float((I.param >> 2u) & 255u) / 10.0, ax = abs(I.uv.x), wx = I.fp, wy = max(length(float2(length(I.dPx), length(I.dPy))), I.fp), lane = fast ? hw / 3.05 : 3.75; if (style == 4u) lane = 0.0; else if (style != 0u) lane = 99.0; float line_ = style == 3u ? aaBox(ax, hw - .55, hw - .43, wx) : aaBox(ax, hw - .62, hw - .47, wx), dash = aaBox(ax, lane - .075, lane + .075, wx) * stripes(I.uv.y, 10.0, 0.0, 5.0, wy); float3 pc = float3(.72, .72, .70);
      if (!fast && style != 3u) { float c2 = style == 1u ? aaBox(ax, -.1, .07, wx) : aaBox(ax, .07, .20, wx); if (c2 > line_) { line_ = c2; pc = float3(.72, .46, .05); } } line_ = max(line_, dash); if (style == 2u) line_ = 0.0; line_ *= smoothstep(.12, .42, noise2(P.xz * .7, 1.0).y + .22); s.albedo = lerp(s.albedo, pc, line_ * .9); s.rough = lerp(s.rough, .42, line_);
      float t = abs(abs(ax - (fast ? 0.0 : lane * .5)) - .8); if (style != 0u) t = abs(abs(ax - hw * .47) - .78); rut = exp(-t * t * 9.0); s.albedo *= 1.0 - .16 * rut; }
    float lvl = noise1(P.xz / 19.0, 1.0) * .68 + noise2(P.xz / 5.3 + .37, 1.0).x * .32 + rut * .045 - (walk ? .06 : 0.0), pud = smoothstep(.535, .60, lvl + (.5 - n.z) * .05) * wet, damp = wet * .92; if (abs(I.N.y) < .7) { pud = 0.0; damp *= .4; } s.wet = max(damp, pud); s.albedo *= lerp(1.0, .46, damp); s.rough = lerp(lerp(s.rough, .30, damp * .85), .05, pud); s.N = bump(I.N, slope * lerp(1.0, .55, damp) * (1.0 - pud), .62); film = false; }
  else if (m == M_OFFICE || m == M_APARTMENT || m == M_SHOP || m == M_SKYLINE) { windows(I, s); film = false; }
  else if (m == M_CURTAIN) { glassTower(I, s); film = false; }
  else if (m == M_TERRAIN) { float n1 = noise1(P.xz / 37.0, 0.0), n2 = noise2(P.xz / 5.7 + .31, max(lod - 2.0, 0.0)).x, n3 = noise2(P.xz / 1.3 + .7, lod).y, n = n2 * .5 + n3 * .5; float3 grass = lerp(float3(.030, .046, .014), float3(.082, .078, .030), saturate(n1 * .7 + n2 * .5 - .1)) * (.45 + 1.1 * n), litter = lerp(float3(.040, .028, .017), float3(.030, .040, .014), smoothstep(.45, .7, n)) * (.4 + 1.2 * n);
    if (I.param == 2u) grass *= float3(1.42, 1.18, .95); else if (I.param == 3u) grass *= float3(.62, .98, .62); else if (I.param == 4u) grass *= float3(1.62, 1.42, .82); else if (I.param == 5u) grass *= float3(.78, 1.22, .72);
    float wf = smoothstep(.3, .7, I.col.r + (n2 - .5) * .4), wg = smoothstep(.35, .65, I.col.g + (n - .5) * .7), wr = smoothstep(.35, .65, I.col.b + (n1 - .5) * .5); float4 g = face(I, .5, L_GRASS), l = face(I, 1.0 / 3.0, L_LITTER), o = face(I, 1.0 / 2.2, L_OLDROAD), r = face(I, 1.0 / 5.4, L_CLIFF); float3 land = lerp(grass * lum(g.rgb) * 13.3, l.rgb * lum(litter) * 24.0, wf); s.albedo = lerp(lerp(land, o.rgb * float3(1.45, 1.38, 1.26), wg), r.rgb * (.45 + .6 * n2), wr); s.rough = .86; if (I.fp < .12) s.N = bump(I.N, faceN(I, .5, L_GRASS).xy * 2.0 - 1.0, .8 * saturate(1.3 - I.fp * 10.0) * (1.0 - wr)); }
  else if (m == M_CONCRETE || m == M_ROOF || m == M_TUNNEL) { float4 a = face(I, 1.0 / 2.71, L_CONCRETE); s.albedo = a.rgb * (m == M_ROOF ? float3(.55, .56, .55) : I.col.rgb * 1.9); s.rough = a.a; s.N = bump(I.N, faceN(I, 1.0 / 2.71, L_CONCRETE).xy * 2.0 - 1.0, .8); if (m == M_TUNNEL) { film = false; if (I.param == 1u) { s.albedo = float3(.6, .58, .53) * (.75 + .4 * a.r); s.rough = .25; } } }
  else if (m == M_METAL || m == M_GALV) { float4 a = face(I, m == M_METAL ? .8 : 1.2, L_METAL); if (m == M_METAL) { s.albedo = I.col.rgb * (.72 + .55 * a.r); s.rough = .28 + .3 * a.a; s.emissive = I.col.rgb * glow * .055 * keyCol.w; } else if (I.param > 0u) { s.albedo = float3(0.0, 0.0, 0.0); s.rough = .9; s.emissive = glimpse(I.P, reflect(-I.V, I.N)) * .86; film = false; } else { s.albedo = float3(.52, .54, .55) * (.7 + .5 * a.r); s.metal = .8; s.rough = .30 + .25 * a.a; } }
  else if (m == M_EMISSIVE) { s.albedo = I.col.rgb * .3; s.emissive = I.col.rgb * I.col.rgb * glow * 1.15; if ((I.param & 512u) != 0u) { bool side = I.tint.g > .5; float u = fmod(cam.w + floor(I.tint.r * 8.0 + .5) * 3.25, 26.0); if (side) u = fmod(u + 12.5, 26.0); uint now = u < (side ? 9.0 : 10.0) ? 2u : u < (side ? 11.5 : 12.0) ? 1u : 0u; float lit = now == ((I.param >> 10u) & 3u) && I.tint.b > .5 ? 26.0 : 0.0; s.emissive = I.col.rgb * I.col.rgb * lit; s.albedo = I.col.rgb * .04; } else if ((I.param & 256u) == 0u) s.emissive *= lerp(.05, 1.0, keyCol.w); s.rough = .25; film = false; }
  else if (m == M_SIGN || m == M_SCREEN) { float3 t = pow(GRAD2(signs, I.uv, I.uvx, I.uvy).rgb, 2.2); s.albedo = t * .25 * (m == M_SIGN ? lerp(2.4, 1.0, keyCol.w) : 1.0); s.emissive = t * t * glow * .85 * (m == M_SIGN ? lerp(.45, 1.0, keyCol.w) : 1.0); s.rough = .14; film = false; }
  else if (m == M_BARK) { int layer = I.param == 1u ? L_SAKURA : I.param == 2u ? L_ZELKOVA : L_CEDAR; float4 a = unroot(LEVEL(texA, float2(atan2(I.N.x, I.N.z) / 6.28318, -P.y / 2.2), layer, log2(max(I.fp * .5 * TEX, 1.0)))); s.albedo = a.rgb * (I.param != 0u ? float3(.8, .8, .8) : I.col.rgb * 2.6); s.rough = max(a.a, .6); }
  else if (m == M_LEAF) { s.albedo = I.col.rgb * I.col.rgb * I.tint.rgb; float ax = abs(I.uv.x), k = saturate(1.3 - I.fp * 2.2); if (I.param == 1u) s.albedo *= .62 + .75 * ax + .25 * I.uv.y; else if (I.param >= 4u) s.albedo *= lerp(.95, .50 + .85 * h21(floor(I.uv * float2(9.0, 16.0)), 13u), k) * (.62 + .30 * ax + .30 * I.uv.y); else if (I.param > 1u) s.albedo *= .62 + .72 * h21(floor(I.uv), 11u); s.rough = .55; s.coat = .1; }
  else if (m == M_WATER) { float t = cam.w; bool river = length(I.N.xz) > .004; float2 q = river ? I.uv - float2(0.0, t * 1.3) : P.xz, drift = river ? float2(0.0, 0.0) : float2(t, t); float2 a = LEVEL(texN, q * .021 + drift * .008, L_WAVES, 0.0).xy * 2.0 - 1.0, b = LEVEL(texN, q * .093 - drift * float2(.021, .013), L_WAVES, log2(max(I.fp * 60.0, 1.0))).xy * 2.0 - 1.0; float k = saturate(1.0 - I.fp * .7); s.N = normalize(I.N + float3(a.x * .10 + b.x * .08 * k, 0.0, a.y * .10 + b.y * .08 * k)); s.albedo = float3(.004, .014, .018); s.rough = .08 + .10 * saturate(I.fp * .4); film = false; }
  else if (m == M_CARBODY || m == M_KEIBODY) car(I, s);
  else if (m == M_RUBBER) { s.albedo = float3(.022, .022, .022); s.rough = .72; }
  else if (m == M_RIM) { s.albedo = I.param == 2u ? float3(.55, .55, .55) : float3(.17, .175, .185); s.metal = 1.0; s.rough = .25; }
  else if (m == M_DISC) { s.albedo = float3(.5, .5, .5); s.metal = 1.0; s.rough = .32; s.emissive = float3(1.0, .16, .025) * 9.0 * sq(sq(saturate(I.tint.w))) * smoothstep(.085, .13, length(I.L.yz)); }
  else if (m == M_PAINT || m == M_DECALSIGN) { float w = noise2(P.xz * .7, 1.0).y; float k = lerp(.35, 1.0, smoothstep(.10, .45, w + .2)) * lerp(1.0, .62, wet); s.albedo = float3(.74, .74, .74) * k; s.rough = lerp(.45, .16, wet); s.wet = wet; film = false; }
  else if (m == M_PLASTIC) { s.albedo = float3(.85, .13, .02); if (I.L.y > .28 && I.L.y < .47 && abs(I.Nl.y) < .7) s.albedo = float3(.8, .8, .8); if (I.L.y < .05) s.albedo = float3(.03, .03, .03); s.rough = .45; }
  else if (m == M_KAWARA) { float big = noise2(P.xz * .31, 1.0).x; s.albedo = I.col.rgb * (.55 + .7 * big); s.rough = .42; if (I.param == 1u) { float2 q = I.uv / float2(.27, .235), f = frac(q); float k = saturate(1.3 - I.fp * 9.0), v = h21(floor(q), 3u); s.albedo *= lerp(1.0, (.72 + .5 * v) * lerp(.35, 1.0, smoothstep(0.0, .14, f.y)) * (.55 + .45 * smoothstep(0.0, .25, min(f.x, 1.0 - f.x))), k); } }
  else if (m == M_SIDING) { uint kind = I.param & 7u; float x = I.uv.x, y = I.uv.y, k = saturate(1.2 - I.fp * 12.0); s.albedo = I.col.rgb * lerp(.62, 1.05, noise1(float2(x * .13, y * .03), 1.0)); s.rough = .6; if (kind < 2u || kind == 3u || kind == 5u) s.albedo *= I.tint.rgb;
    if (kind == 0u) s.albedo *= lerp(1.0, lerp(.35, 1.0, smoothstep(0.0, .09, frac(y / .19))), k); else if (kind == 2u) { float f = frac(x / .15); s.albedo *= (.55 + .8 * noise2(float2(x * 1.7, y * .11), 1.0).y) * lerp(1.0, smoothstep(0.0, .07, min(f, 1.0 - f)) * .75 + .25, k); } else if (kind == 5u) { float2 q = float2(x / .232, y / .068); q.x += .5 * fmod(floor(q.y), 2.0); float2 f = frac(q), e = min(f, 1.0 - f) * float2(.232, .068); float k5 = saturate(1.25 - I.fp * 38.0); s.albedo *= lerp(.80, lerp(.55, .70 + .48 * h21(floor(q), 5u), smoothstep(.002, .006, min(e.x, e.y))), k5); } else s.albedo *= .78 + .42 * noise2(float2(x, y) * .9, 1.0).y;
    float low = smoothstep(1.5, .35, y + noise2(float2(x, y) * .21, 1.0).x * .9); s.albedo *= 1.1 * lerp(float3(1.0, 1.0, 1.0), float3(.72, .72, .68), low); }
  else if (m == M_HOUSEWIN) { bool shop = ((I.param >> 20u) & 1u) != 0u; uint cs = (I.param & 63u) * 131u + uint(dot(I.tint.rgb, float3(251.0, 4091.0, 65521.0))); float2 sz = shop ? float2(2.7, 2.6) : max(float2(float((I.param >> 6u) & 63u), float((I.param >> 12u) & 63u)) / 10.0, .3), uv = I.uv; if (shop) { cs = uint(int(floor(uv.x / sz.x)) + 40) * 977u + 5u; uv.x -= floor(uv.x / sz.x) * sz.x; } bool lit = shop || h11(cs + 9u) < .42; float3 lc = shop ? float3(.85, .95, 1.0) : lerp(float3(1.0, .66, .34), float3(1.0, .86, .64), h11(cs + 1u)); float fr = 1.0 - aaBox(uv.x, .045, sz.x - .045, I.fp) * aaBox(uv.y, .045, sz.y - .045, I.fp); fr = max(fr, aaBox(uv.x, sz.x * .5 - .022, sz.x * .5 + .022, I.fp));
    s.albedo = lerp(float3(.012, .012, .012), shop ? float3(.5, .5, .5) : float3(.16, .155, .15), fr); s.rough = lerp(.05, .35, fr); if (lit) s.emissive = lc * .34 * (shop ? 1.5 : .45 + .6 * h11(cs + 2u)) * (.7 + .5 * saturate(uv.y / sz.y)) * (.85 + .15 * sin(uv.x * 40.0)) * (1.0 - fr) * lerp(.10, 1.0, keyCol.w); }
  else if (m == M_WOOD) { float n = noise2(float2(dot(I.L.xz, float2(1.3, 1.1)), I.L.y * .13) * 2.0, 1.0).y; s.albedo = I.param == 1u ? float3(.44, .050, .016) * (.90 + .16 * n) : I.col.rgb * (.4 + 1.1 * n); s.rough = I.param == 1u ? .38 : .72; }
  else if (m == M_ROCK) { float4 a = face(I, 1.0 / 2.7, L_CLIFF); float k = smoothstep(.25, .8, I.N.y + (noise2(P.xz * .4, 1.0).x - .5) * 1.1); s.albedo = lerp(a.rgb, face(I, 1.0 / 3.0, L_MOSSROCK).rgb * float3(.62, .72, .55), k); s.rough = a.a; s.N = bump(I.N, faceN(I, 1.0 / 2.7, L_CLIFF).xy * 2.0 - 1.0, 1.1); }
  else if (m == M_STONE) { float4 a = face(I, 1.0 / 2.0, L_BOULDER); s.albedo = a.rgb * I.col.rgb * 2.2; s.rough = max(a.a, .5); s.N = bump(I.N, faceN(I, 1.0 / 2.0, L_BOULDER).xy * 2.0 - 1.0, .8); }
  else if (m == M_SCAN) { int layer = int(I.param); float4 a = GRAD(texA, I.uv, layer, I.uvx, I.uvy); bool cut = layer == L_FERN || layer == L_SPRIG; s.albedo = a.rgb * a.rgb * I.col.rgb; if (cut) s.albedo *= I.tint.rgb; s.rough = cut ? .6 : max(a.a, .12); }
  else if (m == M_SNOW) { float n = noise2(P.xz / 5.0, 1.0).x; s.albedo = float3(.80, .84, .90) * I.col.rgb * (.86 + .2 * n); s.rough = .7; film = false; }
  else if (m == M_SAND) { float n = noise2(P.xz / 2.0, max(lod - 1.0, 0.0)).y; s.albedo = float3(.46, .37, .24) * I.col.rgb * (.75 + .4 * n); s.rough = .9; }
  else if (m == M_THATCH) { float n = noise2(float2(I.uv.x * 2.0, I.uv.y * .25), 1.0).y; s.albedo = I.col.rgb * (.55 + .7 * n); s.rough = .95; }
  else if (m == M_SHOJI) { float g = max(1.0 - stripes(I.uv.x, .30, .012, .288, I.fp), 1.0 - stripes(I.uv.y, .36, .012, .348, I.fp)); s.albedo = lerp(float3(.62, .58, .50), float3(.10, .06, .035), g); s.emissive = float3(1.0, .66, .34) * .42 * (1.0 - g) * keyCol.w; s.rough = .9; film = false; }
  else if (m == M_FALLS) { float n = noise1(float2(I.uv.x * .35, I.uv.y * .06 - cam.w * .25), 0.0) * .6 + noise2(float2(I.uv.x * 1.3, I.uv.y * .16 - cam.w * .55), 0.0).x * .4; s.albedo = lerp(float3(.20, .27, .30), float3(.86, .90, .93), smoothstep(.32, .62, n)); s.rough = .35; film = false; }
  else if (m == M_RUST) { float n = noise1(I.uv * .23, 1.0) * .6 + noise2(I.uv * 1.1, 1.0).y * .4; s.albedo = lerp(I.col.rgb * .8, float3(.17, .062, .024), smoothstep(.40, .62, n)); s.rough = .8; }
  else if (m == M_BALLAST) { float4 a = face(I, 1.0 / 1.4, L_OLDROAD); s.albedo = a.rgb * float3(1.5, 1.4, 1.3); s.rough = .95; }
  else if (m == M_TRIM) { s.albedo = float3(.028, .028, .030); s.rough = .7; film = false; if (I.param == 10u) s.albedo = float3(.05, .05, .052); }
  else if (m == M_VPAINT) { s.albedo = I.tint.rgb; s.rough = .32; s.coat = 1.0; }
  else if (m == M_GLASS) { s.albedo = float3(.008, .008, .009); s.rough = .04; }
  else if (m == M_LAMP) { s.rough = .15; film = false; if (I.param == 0u) { s.albedo = float3(.55, .55, .55); s.emissive = float3(.95, .96, 1.0) * 22.0 * I.extra.x; } else if (I.param == 1u) { s.albedo = float3(.32, .010, .008); s.emissive = float3(1.0, .035, .02) * (1.6 * I.extra.x + 14.0 * I.tint.w); } else { s.albedo = float3(.5, .20, .02); s.emissive = float3(1.0, .4, .05) * .25 * I.extra.x; } }
  if (film && s.coat < .5) { float e = wet * saturate(I.N.y * .8 + .45); s.albedo *= lerp(1.0, .68, e); s.rough *= lerp(1.0, .6, e); s.wet = e; }
  s.rough = clamp(s.rough, .04, 1.0); return s; }

float shadowAt(float3 P, float3 N) {
  if (misc.w < .5) return 1.0; float3 at = P + N * .06; for (int c = 0; c < 3; c++) { float4 q = MUL(shadowProj[c], float4(at, 1.0)); if (max(abs(q.x), abs(q.y)) < .97 && q.z > 0.0 && q.z < 1.0) { float2 uv = float2(q.x * .5 + .5, .5 - q.y * .5); float s = 0.0; for (int k = 0; k < 9; k++) s += COMPARE(shadowMap, uv + float2(float(k % 3) - 1.0, float(k / 3) - 1.0) * (1.2 / 2048.0), c, q.z); return s / 9.0; } } return 1.0; }
float3 shine(float3 L, float3 V, float3 N, float3 f0, float rough) { float3 H = normalize(L + V); float a2 = sq(rough * rough), nh = saturate(dot(N, H)), nl = saturate(dot(N, L)), nv = saturate(dot(N, V)) + .02, d = nh * nh * (a2 - 1.0) + 1.0, D = a2 / (3.14159 * d * d + .0000001), G = .5 / (nl * sqrt(nv * nv * (1.0 - a2) + a2) + nv * sqrt(nl * nl * (1.0 - a2) + a2) + .0001); return (f0 + (1.0 - f0) * pow(1.0 - saturate(dot(V, H)), 5.0)) * min(D * G, 60.0) * nl; }
float3 lampLight(Lamp l, float3 P, float3 N, float3 V, float3 diffuse, float3 f0, float rough) {
  float3 d = l.at.xyz - P; float d2 = dot(d, d), r2 = l.at.w * l.at.w; if (d2 > r2) return float3(0.0, 0.0, 0.0); float3 L = d / max(sqrt(d2), .0001); float w = sq(saturate(1.0 - sq(d2 / r2))), cone = l.colour.w <= -1.0 ? 1.0 : smoothstep(l.colour.w, l.colour.w + .22, dot(-L, l.dir.xyz)); if (cone <= 0.0) return float3(0.0, 0.0, 0.0); float3 e = l.colour.rgb * (w * cone / (d2 + l.dir.w * l.dir.w + (l.colour.w > .87 ? 70.0 : .05))); return e * (diffuse * saturate(dot(N, L)) + shine(L, V, N, f0, max(rough, .12))); }
float3 shade(Surf s, float3 P, float3 V) {
  float3 N = s.N; if (dot(N, V) < 0.0) N = normalize(N - V * dot(N, V) * 1.02); float3 diffuse = s.albedo * (1.0 - s.metal) / 3.14159, f0 = lerp(float3(.04, .04, .04), s.albedo, s.metal), c = s.emissive * (gradeMid.w > .5 ? .5 + .5 * saturate(cloudCol.w) : 1.0); float rough = s.coat > .5 ? .12 : s.rough;
  float up = N.y * .5 + .5; float3 zen = skyAt(float3(0.0, 1.0, 0.0), false), rim = skyAt(normalize(float3(N.x, .25, N.z)), false), amb = lerp(rim * .30, zen * .55 + rim * .45, up) + float3(.040, .034, .046) * keyCol.w * (.6 + .4 * up); if (gradeMid.w > .5) amb *= 1.0 - .45 * (1.0 - saturate(cloudCol.w)); c += s.albedo * (1.0 - s.metal * .7) * amb;
  float nl = dot(N, key.xyz); if (nl > 0.0 && lum(keyCol.rgb) > .01) { float open = shadowAt(P, N) * lerp(1.0, .035, smoothstep(.62, .95, weather.w)); c += keyCol.rgb * open * (diffuse * nl + shine(key.xyz, V, N, f0, max(rough, .10))); }
  float2 g = clamp(floor((P.xz - world.xy) / world.z), 0.0, world.w - 1.0); uint base = (uint(g.y) * uint(world.w) + uint(g.x)) * 12u, n = cells[base] & 0xffffu;
  for (uint i = 0u; i < n; i++) { uint k = i + 1u, v = cells[base + (k >> 1u)]; uint id = (k & 1u) != 0u ? v >> 16u : v & 0xffffu; Lamp l = lamps[id]; float on = l.colour.w < -2.5 ? 1.0 : keyCol.w; if (on > .001) c += lampLight(l, P, N, V, diffuse, f0, rough) * on; }
  uint count = uint(misc.x); for (uint j = 0u; j < count; j++) c += lampLight(moving[j], P, N, V, diffuse, f0, rough);
  float3 R = reflect(-V, N); R.y = abs(R.y) * .98 + .02; float fr = pow(1.0 - saturate(dot(N, V)), 5.0), gloss = sq(1.0 - rough); float3 env = lerp(skyAt(normalize(R), false), amb, saturate(rough * 1.4)); c += env * (f0 + (max(float3(gloss, gloss, gloss), f0) - f0) * fr) * (s.metal > .5 ? 1.0 : .85); return c; }
float3 haze(float3 c, float3 P) { float3 v = P - cam.xyz; float d = length(v); return lerp(fogColour(v / max(d, .001)), c, fogShare(cam.y, P.y, d)); }
float4 store(float3 c) { c = min(max(c, 0.0), 400.0); return float4(c, log2(clamp(lum(c), .004, 6.0))); } // alpha: for the automatic exposure

VOut place(VIn v) { VOut o; float4 l = float4(v.pos, 1.0); float3 w = float3(dot(v.m0, l), dot(v.m1, l), dot(v.m2, l)), n = octDec(v.normal); o.wp = w; o.lp = v.pos; o.ln = n; o.n = float3(dot(v.m0.xyz, n), dot(v.m1.xyz, n), dot(v.m2.xyz, n)); o.pos = MUL(viewProj, float4(w, 1.0)); o.uv = v.uv; o.colour = v.colour; o.tint = v.tint; o.extra = v.extra; o.mat = v.mat; return o; }
bool gone(uint mat, float2 uv, float2 fw) { uint m = mat & 255u, k = mat >> 8u; if (m == M_LEAF && k != 0u) return !leafCut(k, uv, fw); if (m == M_SCAN && (k == uint(L_FERN) || k == uint(L_SPRIG))) { float l = log2(max(max(fw.x, fw.y) * TEX, 1.0)); return LEVEL(texA, uv, int(k), l).a < .5 - .06 * min(l, 5.0); } return false; }
float4 solid(VOut i, int kind) { // kind: 1 leaves with cut-outs, 2 cars and painted signs
  float2 ux = DDX(i.uv), uy = DDY(i.uv), fw = abs(ux) + abs(uy); float3 px = DDX(i.wp), py = DDY(i.wp); uint m = i.mat & 255u; if (kind == 1 && gone(i.mat, i.uv, fw)) DISCARD; if (kind == 2 && m == M_DECALSIGN && GRAD2(signs, i.uv, ux, uy).r < .5) DISCARD; if (kind == 2 && i.extra.z > .5 && (m == M_CARBODY || m == M_KEIBODY) && glassAt(m == M_KEIBODY ? 4u : i.mat >> 8u, i.lp, normalize(i.ln)) > 0.0) DISCARD;
  In I; I.mat = m; I.param = i.mat >> 8u; I.uv = i.uv; I.uvx = ux; I.uvy = uy; I.P = i.wp; I.L = i.lp; I.N = normalize(i.n); I.Nl = normalize(i.ln); I.V = normalize(cam.xyz - i.wp); I.dPx = px; I.dPy = py; I.col = i.colour; I.tint = i.tint; I.extra = i.extra; I.fp = max(min(length(px), length(py)), length(i.wp - cam.xyz) * camUp.w * 2.0 / camFwd.w * .8); if (dot(I.N, I.V) < 0.0) { if (m == M_CARBODY || m == M_KEIBODY) { I.mat = M_TRIM; I.param = 10u; } I.N = -I.N; I.Nl = -I.Nl; }
  Surf s = surface(I); float4 o = store(haze(shade(s, i.wp, I.V), i.wp));
  if (i.extra.y > 1.5 ? m == M_TRIM : i.extra.x > .5) { float even = log2(clamp(.115 * gradeMid.x / max(misc.y, .001), .004, 6.0)); o.a = lerp(o.a, even, i.extra.y > 1.5 ? .88 : .95 * smoothstep(16.0, 10.0, length(i.wp - cam.xyz))); } // a car right in front and the own cabin hardly count for the exposure, as in autoExposure
  return o; }
float4 pane(VOut i) { uint m = i.mat & 255u; if ((m == M_CARBODY || m == M_KEIBODY) && glassAt(m == M_KEIBODY ? 4u : i.mat >> 8u, i.lp, normalize(i.ln)) <= 0.0) DISCARD; float3 V = normalize(cam.xyz - i.wp), N = normalize(i.n); if (dot(N, V) < 0.0) N = -N; Surf s; s.albedo = float3(.006, .006, .006); s.emissive = float3(0.0, 0.0, 0.0); s.N = N; s.metal = 0.0; s.rough = .06; s.coat = 0.0; s.wet = 0.0; float3 c = shade(s, i.wp, V); float a = .42 + .5 * pow(1.0 - saturate(dot(N, V)), 4.0); return float4(c, a); }
POut corner(uint id) { POut o; float2 q = float2(float((id << 1u) & 2u), float(id & 2u)); o.pos = float4(q.x * 2.0 - 1.0, 1.0 - q.y * 2.0, 0.0, 1.0); o.uv = q; o.colour = float4(0.0, 0.0, 0.0, 0.0); o.p = float4(0.0, 0.0, 0.0, 0.0); return o; }
float4 skyPixel(POut i) { float2 q = i.uv * 2.0 - 1.0; float3 d = normalize(camFwd.xyz + camRight.xyz * (q.x * camRight.w) - camUp.xyz * (q.y * camUp.w)); float3 c = skyAt(d, true); float mu = dot(d, key.xyz); c += keyCol.rgb * (sun.w > .5 && sun.y > -.05 ? 60.0 : 8.0) * smoothstep(.99994, .99998, mu) * (1.0 - .97 * smoothstep(.4, .9, weather.w)); return store(c); }
float2 cornerOf(uint id) { uint k = id < 3u ? id : id - 2u; if (id == 4u) k = 2u; if (id == 3u) k = 1u; if (id == 5u) k = 3u; return float2(float(k & 1u), float(k >> 1u)); }
POut puff(uint id, uint copy) { POut o; Part k = parts[copy]; float2 q = cornerOf(id); float life = saturate(k.vel.w / max(k.more.y, .001)); o.uv = q * 2.0 - 1.0; o.p = float4(k.more.x, 0.0, 0.0, 0.0);
  if (k.more.x > 1.5) { float4 a = MUL(viewProj, float4(k.at.xyz, 1.0)), b = MUL(viewProj, float4(k.at.xyz - k.vel.xyz * .022, 1.0)); float2 d = normalize(a.xy / a.w - b.xy / b.w + .00001); o.pos = lerp(a, b, q.y); o.pos.xy += float2(-d.y, d.x) * (q.x * 2.0 - 1.0) * .0016 * o.pos.w; o.colour = k.colour * life; if (a.w < .2 || b.w < .2) o.pos = float4(2.0, 2.0, 0.0, 1.0); return o; }
  float3 w = k.at.xyz + (camRight.xyz * o.uv.x + camUp.xyz * o.uv.y) * k.at.w; o.pos = MUL(viewProj, float4(w, 1.0)); float3 air = skyAt(float3(0.0, 1.0, 0.0), false) * .6 + keyCol.rgb * .10 + float3(.05, .045, .05) * keyCol.w; o.colour = float4(air * k.colour.rgb, k.colour.a * life * (1.0 - life) * 4.0 * smoothstep(.6, 3.0, length(k.at.xyz - cam.xyz))); return o; }
POut drop(uint id, uint copy) { POut o; float2 q = cornerOf(id); float3 r = float3(h11(copy * 3u), h11(copy * 3u + 1u), h11(copy * 3u + 2u)), B = float3(34.0, 15.0, 34.0), vel = float3(1.1, -9.5 - 2.5 * r.x, .5), p = r * B + vel * cam.w; p = p - floor((p - cam.xyz) / B + .5) * B; float3 e = p + (vel - speed.xyz * .75) * .020; float4 a = MUL(viewProj, float4(p, 1.0)), b = MUL(viewProj, float4(e, 1.0)); float asp = camRight.w / camUp.w, dist = length(p - cam.xyz); float2 d = normalize((b.xy / b.w - a.xy / a.w) * float2(asp, 1.0) + .00001); o.pos = lerp(a, b, q.y); o.pos.xy += float2(-d.y / asp, d.x) * (q.x * 2.0 - 1.0) * max(.0022 / max(dist * camUp.w, .1), .55 / camFwd.w) * o.pos.w; if (a.w < .4 || b.w < .4) o.pos = float4(2.0, 2.0, 0.0, 1.0);
  o.uv = q * 2.0 - 1.0; o.p = float4(2.0, 0.0, 0.0, 0.0); o.colour = float4(skyAt(float3(0.0, 1.0, 0.0), false) * .9 + float3(.10, .10, .12) * keyCol.w, .30 * misc.z * smoothstep(17.0, 9.0, dist) * smoothstep(.4, 1.6, dist)); return o; }
float4 puffPixel(POut i) { if (i.p.x > 1.5) return i.colour; float r = length(i.uv), n = noise2(i.uv * .16 + i.colour.a * .7, 0.0).x, a = i.colour.a * smoothstep(1.0, .1, r + (n - .5) * .9); return float4(i.colour.rgb, a); }

float3 film(float3 c) { c = float3(dot(c, float3(.59719, .35458, .04823)), dot(c, float3(.076, .90834, .01566)), dot(c, float3(.0284, .13383, .83777))); c = (c * (c + .0245786) - .000090537) / (c * (.983729 * c + .432951) + .238081); return saturate(float3(dot(c, float3(1.60475, -.53108, -.07367)), dot(c, float3(-.10208, 1.10813, -.00605)), dot(c, float3(-.00327, -.07276, 1.07602)))); }
// The dashcam of 5_post.metal in short: the same lens, tint, curve, sharpening and squeezed blocks, the glow from the small copies of the picture, no rays and no drops.
float2 dashLens(float2 d) { return d * (.918 + .100 * dot(d, d)) + float2(0.0, .010); }
float3 dashGrade(float day, float r2, float3 c) { c *= misc.y; float l = lum(c); c *= lerp(.42 + .66 * smoothstep(0.0, .22, l), .40 + .68 * smoothstep(0.0, .26, l), day);
  float hi = max(c.r, max(c.g, c.b)), sat = (hi - min(c.r, min(c.g, c.b))) / max(hi, .0001); c = lerp(c, l * float3(1.66, .88, .40), (1.0 - day) * (.30 + .55 * (1.0 - smoothstep(.25, 2.5, l))) * (1.0 - smoothstep(.20, .75, sat))); c *= lerp(float3(1.10, .97, .88), float3(1.0, 1.01, .97), day) * (1.0 - lerp(.95, .80, day) * r2 * .62);
  float gain = lerp(1.15, 1.55, day), top = max(c.r, max(c.g, c.b)); c = max(c, 0.0); c = lerp(1.0 - exp(-c * gain), c * ((1.0 - exp(-top * gain)) / max(top, .0001)), .5 * (1.0 - .4 * day) * (1.0 - smoothstep(2.5, 9.0, l))); l = lum(c); c = lerp(float3(l, l, l), c, lerp(1.16, .84, day)); float gamma = 1.0 / 2.2; c = pow(max(c, 0.0), float3(gamma, gamma, gamma)); float3 q = saturate(c);
  return lerp(c, q * q * (3.0 - 2.0 * q), lerp(.62, .60, day)) + lerp(float3(.016, .009, .005), float3(.012, .014, .017), day); }
float4 dashcam(POut i) { float asp = camRight.w / camUp.w, day = 1.0 - saturate(cloudCol.w), go = saturate(length(speed.xyz) / 45.0); float2 wide = float2(asp, 1.0), d = (i.uv - .5) * wide; float r2 = dot(d, d), edge = smoothstep(.10, .95, r2); float2 g = dashLens(d), uv = g / wide + .5, e = abs(g) - wide * .5 + .055; float rim = 1.0 - smoothstep(-.020, .004, length(max(e, 0.0)) - .055 + min(max(e.x, e.y), 0.0)); float2 fr = d * (.0022 + .008 * edge) / wide;
  float3 b = float3(0.0, 0.0, 0.0); for (int k = 2; k < 7; k++) b += LEVEL2(image, uv, float(k)).rgb * .2; float keep = lerp(.80, .92, day); float3 veil = b * lerp(float3(1.10, .97, .80), float3(1.0, 1.0, 1.0), day * .7) * lerp(.150, .035, day) * screen.w;
  float3 c = float3(LEVEL2(image, uv + fr, 1.5).r, LEVEL2(image, uv, 1.5).g, LEVEL2(image, uv - fr, 1.5).b), blur = dashGrade(day, r2, c * keep + veil), fine = dashGrade(day, r2, LEVEL2(image, uv, .5).rgb * keep + veil); c = blur + (fine - blur) * lerp(1.0, 2.2, day) * (1.0 - .8 * edge) * (1.0 - .55 * go);
  float tall = camFwd.w, cell = 8.0 * max(tall / 600.0, 1.0); float2 p = i.uv * wide * tall / cell, n = floor(p), f = p - n; float3 mean = float3(0.0, 0.0, 0.0); float gx = 0.0, gy = 0.0; // a block keeps its mean and its slope
  for (int m = 0; m < 4; m++) { float2 o = float2(float(m & 1), float(m >> 1)); float3 v = dashGrade(day, r2, LEVEL2(image, dashLens((n + .25 + .5 * o) * cell / tall - wide * .5) / wide + .5, 2.0).rgb * keep + veil); mean += v * .25; gx += lum(v) * (o.x - .5); gy += lum(v) * (o.y - .5); }
  float lm = lum(mean), l = lum(c), quant = (.024 + .034 * go) * (.7 + .6 * h21(n, uint(cam.w * 5.0))) * (.8 + .4 * frac(cam.w * 1.6)), base = round(lm / quant * 2.0) * quant * .5 + round(gx / quant) * quant * (f.x - .5) * 2.0 + round(gy / quant) * quant * (f.y - .5) * 2.0, res = l - base; base += res * smoothstep(quant * .5, quant * 2.2, abs(res)); c = float3(base, base, base) + lerp(c - l, mean - lm, .55);
  c += (h21(floor(i.pos.xy * 540.0 / tall), uint(cam.w * 30.0)) - .5) * .024 * (1.2 - lum(saturate(c))) * lerp(1.0, .6, day); return float4(max(c, 0.0) * rim * screen.z, 1.0); }
float4 finish(POut i) { if (gradeMid.w > .5) return dashcam(i); float2 d = i.uv - .5; float3 c = LEVEL2(image, i.uv, 0.0).rgb, b = float3(0.0, 0.0, 0.0); for (int k = 2; k < 7; k++) b += LEVEL2(image, i.uv, float(k)).rgb * .2; c += b * .075 * screen.w; c *= misc.y * (1.0 - dot(d, d) * .60); c = film(c * 1.25); float l = lum(c); c = lerp(float3(l, l, l), c, gradeHi.w); c = lerp(c * gradeLo.rgb, c * gradeHi.rgb, smoothstep(.05, .6, l)); float gamma = 1.0 / 2.2; c = pow(max(c, 0.0), float3(gamma, gamma, gamma)); float3 q = saturate(c); c = lerp(c, q * q * (3.0 - 2.0 * q), gradeLo.w) * (1.0 - gradeMid.y) + gradeMid.y; c += (h21(i.pos.xy, uint(cam.w * 60.0)) - .5) * speed.w; return float4(c * screen.z, 1.0); }
POut mark(uint id) { POut o; Mark v = marks[id]; float2 p = v.pos / screen.xy * 2.0 - 1.0; o.pos = float4(p.x, -p.y, 0.0, 1.0); o.uv = v.uv; o.colour = v.colour; o.p = v.p; return o; }
float4 markPixel(POut i) { float4 c = i.colour; float k = i.p.x; float2 wx = DDX(i.uv), wy = DDY(i.uv);
  if (k > .5 && k < 1.5) c.a *= GRAD2(letters, i.uv, wx, wy).r;
  else if (k > 1.5 && k < 2.5) { float2 h = i.p.yz, q = abs(i.uv) - h + i.p.w; float d = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - i.p.w; c.a *= saturate(.5 - d / max(length(wx), .0001)); }
  else if (k > 3.5) { float3 m = GRAD2(mapPic, i.uv, wx, wy).rgb; if (i.uv.x < 0.0 || i.uv.y < 0.0 || i.uv.x > 1.0 || i.uv.y > 1.0) m = float3(.05, .13, .19); c.rgb *= m; }
  else if (k > 2.5) { float r = length(i.uv), a = atan2(i.uv.x, -i.uv.y), w = max(length(wx), .0001), aw = w / max(r, .1); c.a *= saturate((r - i.p.y) / w + .5) * saturate((1.0 - r) / w + .5) * saturate((a - i.p.z) / aw + .5) * saturate((i.p.w - a) / aw + .5); }
  return float4(c.rgb * c.a, c.a); }
//--- entry points
VOut meshVS(VIn v) { return place(v); }
float4 solidPS(VOut i) : SV_Target { return solid(i, 0); }
float4 leafPS(VOut i) : SV_Target { return solid(i, 1); }
float4 carPS(VOut i) : SV_Target { return solid(i, 2); }
float4 panePS(VOut i) : SV_Target { return pane(i); }
void leafShadowPS(VOut i) { float2 fw = abs(DDX(i.uv)) + abs(DDY(i.uv)); if (gone(i.mat, i.uv, fw)) DISCARD; }
POut cornerVS(uint id : SV_VertexID) { return corner(id); }
float4 skyPS(POut i) : SV_Target { return skyPixel(i); }
POut puffVS(uint id : SV_VertexID, uint copy : SV_InstanceID) { return puff(id, copy); }
POut dropVS(uint id : SV_VertexID, uint copy : SV_InstanceID) { return drop(id, copy); }
float4 puffPS(POut i) : SV_Target { return puffPixel(i); }
float4 finishPS(POut i) : SV_Target { return finish(i); }
POut markVS(uint id : SV_VertexID) { return mark(id); }
float4 markPS(POut i) : SV_Target { return markPixel(i); }
