// Passes that only the Windows version has, for what Metal brings along: smaller levels of pictures, upscaling over time (MetalFX on a Mac),
// sharpening, and the step to an HDR display. src/renderer_d3d12.cpp puts this behind the shaders tools/hlsl.py writes, whose Frame, samplers and grid size it uses.
RWTexture2DArray<float4> mips_from : register(u0); RWTexture2DArray<float4> mips_to : register(u1);
[numthreads(8, 8, 1)] void mips(uint3 id : SV_DispatchThreadID) {
  if (any(id >= g_draw.xyz)) return; uint3 s; mips_from.GetDimensions(s.x, s.y, s.z); const uint2 a = min(id.xy * 2, s.xy - 1), b = min(id.xy * 2 + 1, s.xy - 1);
  mips_to[id] = (mips_from[uint3(a, id.z)] + mips_from[uint3(b.x, a.y, id.z)] + mips_from[uint3(a.x, b.y, id.z)] + mips_from[uint3(b, id.z)]) * .25; }

// ---------------------------------------------------------------- upscaling over time
// Every frame samples the scene at slightly different places. Each output pixel gathers the samples that fall near it, follows its surface back to where it was in the last
// picture and adds them to what is known from there. a of the picture counts how much has been gathered.
Texture2D<float4> up_colour : register(t0); Texture2D<float4> up_depth : register(t1); Texture2D<float4> up_motion : register(t2); Texture2D<float4> up_before : register(t3); RWTexture2D<float4> up_to : register(u4);
float3 squeeze(float3 c) { c = max(c, 0); return c / (1 + max(c.r, max(c.g, c.b))); } // bright pixels must not outvote their neighbours
float3 unsqueeze(float3 c) { return c / max(1 - max(c.r, max(c.g, c.b)), 1e-4); }
float3 toY(float3 c) { return float3(dot(c, float3(.25, .5, .25)), dot(c, float3(.5, 0, -.5)), dot(c, float3(-.25, .5, -.25))); }
float3 fromY(float3 c) { const float t = c.x - c.z; return float3(t + c.y, c.x + c.z, t - c.y); }
float4 sharpSample(Texture2D<float4> t, float2 uv, float2 size) { // Catmull-Rom in five reads
  const float2 p = uv * size, c = floor(p - .5) + .5, f = p - c, w0 = f * (-.5 + f * (1 - .5 * f)), w1 = 1 + f * f * (-2.5 + 1.5 * f), w2 = f * (.5 + f * (2 - 1.5 * f)), w3 = f * f * (-.5 + .5 * f), w12 = w1 + w2; const float2 a = (c - 1) / size, b = (c + w2 / w12) / size, d = (c + 2) / size;
  float4 o = t.SampleLevel(sClamp, b, 0) * w12.x * w12.y; float w = w12.x * w12.y; const float4 k = float4(w12.x * w0.y, w0.x * w12.y, w3.x * w12.y, w12.x * w3.y); o += t.SampleLevel(sClamp, float2(b.x, a.y), 0) * k.x + t.SampleLevel(sClamp, float2(a.x, b.y), 0) * k.y + t.SampleLevel(sClamp, float2(d.x, b.y), 0) * k.z + t.SampleLevel(sClamp, float2(b.x, d.y), 0) * k.w; return o / (w + dot(k, 1)); }
[numthreads(8, 8, 1)] void upscale(uint3 id : SV_DispatchThreadID) {
  if (any(id >= g_draw.xyz)) return; const float2 uv = (id.xy + .5) / g_F.outRes, p = uv * g_F.res, ratio = g_F.outRes / g_F.res; const int2 mid = int2(floor(p + g_F.jitter)), last = int2(g_F.res) - 1;
  float3 sum = 0, m1 = 0, m2 = 0, lo = 1e9, hi = -1e9; float ws = 0, sure = 0, near = -1; int2 front = mid;
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
    const int2 q = clamp(mid + int2(x, y), 0, last); const float3 c = toY(squeeze(up_colour.Load(int3(q, 0)).rgb)); const float2 d = float2(mid + int2(x, y)) + .5 - g_F.jitter - p; const float r2 = dot(d, d), w = exp(-2.3 * r2); const float2 e = d * ratio;
    sum += c * w; ws += w; sure = max(sure, exp(-1.1 * dot(e, e))); m1 += c; m2 += c * c; lo = min(lo, c); hi = max(hi, c); const float z = up_depth.Load(int3(q, 0)).r; if (z > near) { near = z; front = q; } }
  const float3 now = sum / ws; const float2 mv = up_motion.Load(int3(front, 0)).xy, from = uv + mv; float3 o = now; float n = sure;
  if (g_F.reset == 0 && all(from > 0) && all(from < 1)) {
    const float4 b = sharpSample(up_before, from, g_F.outRes); float3 h = toY(squeeze(b.rgb)); const float speed = length(mv * g_F.outRes); m1 /= 9; const float3 dev = sqrt(max(m2 / 9 - m1 * m1, 0)), half_ = max(dev * lerp(1.6, 1.1, saturate(speed / 24)), .002); const float3 a0 = max(m1 - half_, lo - .25 * dev), a1 = min(m1 + half_, hi + .25 * dev), centre = (a0 + a1) * .5, ext = max((a1 - a0) * .5, 1e-4);
    const float3 off = (h - centre) / ext; const float far = max(abs(off.x), max(abs(off.y), abs(off.z))); if (far > 1) h = centre + (h - centre) / far; // what no sample nearby can explain is out of date
    const float known = min(max(b.a, 0), lerp(14, 7, saturate(speed / 40))) * (far > 1 ? lerp(1, .45, saturate((far - 1) * .5)) : 1); const float k = sure / max(known + sure, 1e-3); o = lerp(h, now, saturate(max(k, .03 * sure))); n = known + sure; }
  up_to[id.xy] = float4(unsqueeze(max(fromY(o), 0)), n); }

// ---------------------------------------------------------------- motion for DLSS
// The sky is not drawn as a surface and so has no motion of its own: here it gets the one of the camera.
Texture2D<float4> all_depth : register(t0); Texture2D<float4> all_motion : register(t1); RWTexture2D<float2> all_to : register(u2);
[numthreads(8, 8, 1)] void allMotion(uint3 id : SV_DispatchThreadID) {
  if (any(id >= g_draw.xyz)) return; float2 m = all_motion.Load(int3(id.xy, 0)).xy; if (all_depth.Load(int3(id.xy, 0)).r <= 0 && g_F.reset == 0) { const float2 uv = (id.xy + .5) / g_F.res, n = uv * float2(2, -2) + float2(-1, 1); const float3 d = g_F.camFwd.xyz + g_F.camRight.xyz * n.x * g_F.camRight.w + g_F.camUp.xyz * n.y * g_F.camUp.w; const float4 c = MUL(g_F.prevViewProjNJ, float4(d, 0)); if (c.w > 0) m = c.xy / c.w * float2(.5, -.5) + .5 - uv; } all_to[id.xy] = m; }

// ---------------------------------------------------------------- sharpening
// Contrast adaptive sharpening after AMD's published method: the less room a pixel's neighbourhood leaves below white and above black, the less it is sharpened, so edges get no halo.
Texture2D<float4> cas_from : register(t0); RWTexture2D<float4> cas_to : register(u1); cbuffer cas_cb : register(b1) { float cas_amount; }
float3 cas_at(int2 p) { return sqrt(squeeze(cas_from.Load(int3(clamp(p, 0, int2(g_draw.xy) - 1), 0)).rgb)); }
[numthreads(8, 8, 1)] void sharpen(uint3 id : SV_DispatchThreadID) {
  if (any(id >= g_draw.xyz)) return; const int2 p = int2(id.xy); const float3 a = cas_at(p + int2(-1, -1)), b = cas_at(p + int2(0, -1)), c = cas_at(p + int2(1, -1)), d = cas_at(p + int2(-1, 0)), e = cas_at(p), f = cas_at(p + int2(1, 0)), g = cas_at(p + int2(-1, 1)), h = cas_at(p + int2(0, 1)), i = cas_at(p + int2(1, 1));
  const float3 n0 = min(min(min(d, e), min(f, b)), h), x0 = max(max(max(d, e), max(f, b)), h), n = n0 + min(n0, min(min(a, c), min(g, i))), x = x0 + max(x0, max(max(a, c), max(g, i))); const float3 room = sqrt(saturate(min(n, 2 - x) / max(x, 1e-4))), w = -room / lerp(8, 5, cas_amount); const float3 o = saturate((e + (b + d + f + h) * w) / (1 + 4 * w)); cas_to[p] = float4(unsqueeze(o * o), 1); }

// ---------------------------------------------------------------- HDR
// The picture has 1 as ordinary white; Windows wants 1 to mean 80 nits.
Texture2D<float4> show_from : register(t0); cbuffer show_cb : register(b1) { float show_white; }
float4 showFS(FVary i) : SV_Target { return float4(show_from.Load(int3(i.pos.xy, 0)).rgb * show_white, 1); }
// The same as HDR10, which is what generated frames need: wide colours, and brightness in steps the eye sees as equal.
float4 show10FS(FVary i) : SV_Target {
  const float3 c = max(show_from.Load(int3(i.pos.xy, 0)).rgb, 0) * show_white * .008, w = float3(dot(c, float3(.6274, .3293, .0433)), dot(c, float3(.0691, .9195, .0114)), dot(c, float3(.0164, .0880, .8956))), p = pow(saturate(w), .1593017578); return float4(pow((.8359375 + 18.8515625 * p) / (1 + 18.6875 * p), 78.84375), 1); }
float4 maskFS(UVary i) : SV_Target { return uiFS(i).a; } // how much of the interface covers a pixel
