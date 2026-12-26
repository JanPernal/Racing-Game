struct GB { float3 P, N, albedo, emissive; float metal, rough, coat, ao, wet, depth, z; bool sky; float3 V; };
#define GB_PARAMS texture2d<float> gA [[texture(8)]], texture2d<float> gN [[texture(9)]], texture2d<float> gM [[texture(10)]], depth2d<float> gD [[texture(11)]]
inline float3 worldPos(constant Frame& F, float2 px, float d) { float2 n = px / F.res * float2(2, -2) + float2(-1, 1); float4 w = MUL(F.invViewProj, float4(n, d, 1)); return w.xyz / w.w; }
inline GB readG(constant Frame& F, uint2 p, texture2d<float> gA, texture2d<float> gN, texture2d<float> gM, depth2d<float> gD) { GB g; g.depth = gD.read(p); g.sky = g.depth <= 0; g.P = worldPos(F, float2(p) + .5, max(g.depth, 1e-7)); float4 a = gA.read(p), m = gM.read(p); g.albedo = a.rgb; g.metal = a.a; g.N = octDec(gN.read(p).xy); g.rough = m.x; g.coat = m.y; g.ao = m.z; g.wet = m.w; g.V = normalize(F.camPos.xyz - g.P); g.z = F.nearZ / max(g.depth, 1e-7); if (F.loose.z > .5 && g.N.y > .93 && g.coat < .5 && g.wet > 0) g.rough = max(g.rough, .15); return g; } // through the dashcam wet roads draw lamps out into long streaks

// A short march through the depth buffer: the cheap stand-in for a real ray. Returns the distance, or -1. Things outside the picture are missed.
inline float ssTrace(constant Frame& F, depth2d<float> gD, float3 O, float3 d, float tmax, int n, float j, float thick, thread uint2& at) {
  float prev = 0; for (int i = 0; i < n; i++) { float t = tmax * sq((i + j) / n), dz = 0; for (int k = 0; k < 6; k++) { // step 0 is the march; after a crossing five halvings find where the surface really is
      float4 p = MUL(F.viewProj, float4(O + d * t, 1)); if (p.w < .08) return -1; float2 u = p.xy / p.w * float2(.5, -.5) + .5; if (any(u <= 0) || any(u >= 1)) return -1; at = uint2(u * F.res); dz = p.w - F.nearZ / max(gD.read(at), 1e-7); float eps = .015 + .004 * p.w; if (!k && dz < eps) break; if (k == 5) { if (dz > -eps * 2 && dz < thick) return t; return -1; } float step = (tmax * sq((i + j) / n) - prev) * exp2(-float(k + 1)); t += dz > eps ? -step : step; }
    prev = t; } return -1; }

// Direct light: every light in the cell is evaluated analytically (no noise); one is picked by importance and
// shadow-tested, giving a denoisable visibility ratio. A second short ray gives ambient occlusion.
// Passes that trace rays from every second pixel run as two halves of the chessboard (part 1 and 2; 0 is the whole picture): threads that trace then sit together in one SIMD group instead of waiting for each other.
inline uint2 chess(uint2 id, uint part, uint frame) { return part ? uint2(id.x * 2 + ((id.y + frame + part - 1) & 1), id.y) : id; }
// What the lamps of one pixel add up to, and which of them gets the shadow ray.
struct Lamps { float3 sum, L, pos; float w, dist, size; uint sd; };
inline void addLamp(const device Light& l, float on, thread const GB& g, float3 diffA, float3 F0, float a, float nv, float specK, thread Lamps& s) {
  float3 L; float dist; float3 r = lightAt(l, g.P, L, dist) * on; float nl = dot(g.N, L); if (nl <= 0 || lum(r) < 1e-5) return; float a2 = sq(saturate(a + l.size / (3 * dist))); float3 H = normalize(L + g.V); float nh = saturate(dot(g.N, H)), vh = saturate(dot(g.V, H)); float3 Fr = F0 + (1 - F0) * pow(1 - vh, 5.0); float norm_ = sq(a) / a2; float3 spec = Fr * ggxD(a2, nh) * visSmith(a2, nv, nl) * norm_ * specK;
  if (g.coat > .5) { float b2 = .06; spec += g.albedo * .55 * ggxD(b2, nh) * visSmith(b2, nv, nl); } float3 f = r * nl * (diffA + min(spec, 30.0)); float w = lum(f); s.w += w; if (rnd(s.sd) * s.w < w) { s.L = L; s.dist = dist; s.size = l.size; s.pos = float3(l.pos); } s.sum += f; }
kernel void lightDirect(uint2 at0 [[thread_position_in_grid]], constant uint& part [[buffer(8)]], SCENE_PARAMS, GB_PARAMS, texture2d<float, access::write> oD [[texture(12)]], texture2d<float, access::write> oV [[texture(13)]]) {
  uint2 id = chess(at0, part, F.frame); if (any(float2(id) >= F.res)) return; SCENE; GB g = readG(F, id, gA, gN, gM, gD); if (g.sky) { oD.write(0, id); oV.write(1, id); return; }
  uint sd = pcg(id.x + id.y * 4096 + F.frame * 16777619); float nv = max(dot(g.N, g.V), .02); float3 diffA = g.albedo * (1 - g.metal) / M_PI_F, F0 = mix(float3(g.coat > .5 ? .05 : mix(.04, .025, g.wet)), g.albedo, g.metal); float a = max(sq(g.rough), .006); Lamps lamp; lamp.sum = 0; lamp.L = 0; lamp.pos = 0; lamp.w = 0; lamp.dist = 0; lamp.size = 0; lamp.sd = sd;
  float specK = mix(1.0, smoothstep(.10, .32, g.rough), 1.0); bool coat = g.coat > .5;
  const device LightCell& c = cellAt(S, g.P); for (uint i = 0; i < CELL_N(c); i++) { float on = lampOn(F, lights[CELL_I(c, i)]); if (on > .01) addLamp(lights[CELL_I(c, i)], on, g, diffA, F0, a, nv, specK, lamp); } for (uint i = 0; i < F.numDynLights; i++) addLamp(dyn[i], 1, g, diffA, F0, a, nv, specK, lamp);
  float3 sum = lamp.sum, sL = lamp.L, pickPos = lamp.pos; float wsum = lamp.w, sDist = lamp.dist, sSize = lamp.size; sd = lamp.sd;
  bool sunPick = false, leaf = g.coat > .2 && g.coat < .3; if (F.keyCol.g > .001) { float3 L = F.key.xyz; float nl = dot(g.N, L), back = leaf ? saturate(.25 - nl) * .55 + .12 : 0; if (nl > 0 || leaf) { float3 r = F.keyCol.rgb * cloudShade(S, g.P); nl = max(nl, 0.0); float a2 = sq(saturate(a + F.key.w * 1.5)); float3 H = normalize(L + g.V); float nh = saturate(dot(g.N, H)), vh = saturate(dot(g.V, H)); float3 Fr = F0 + (1 - F0) * pow(1 - vh, 5.0), spec = Fr * ggxD(a2, nh) * visSmith(a2, nv, max(nl, .001)); if (coat) { float b2 = .06; spec += g.albedo * .55 * ggxD(b2, nh) * visSmith(b2, nv, max(nl, .001)); }
      float3 f = r * (nl * (diffA + min(spec, 60.0)) + back * diffA * float3(1.5, 1.35, .7) * (1 + 1.5 * pow(saturate(-dot(g.V, L)), 4.0))); if (g.z > 45) { f *= mix(1.0, smoothstep(.12, .50, skySeen(S, g.P + g.N * 1.5).x), saturate((g.z - 45) / 30)); } float w = lum(f); wsum += w; if (rnd(sd) * wsum < w) { sunPick = true; } sum += f; } }
  float bias = .012 + g.z * .0006; float3 O = g.P + g.N * bias; float vis = 1;
  if (sunPick && wsum > 1e-5) { float3 q = normalize(F.key.xyz + (float3(rnd(sd), rnd(sd), rnd(sd)) * 2 - 1) * F.key.w); if (leaf) O += q * (.25 + .5 * rnd(sd));
#if Q_SHADOW == 1
    uint2 at; vis = ssTrace(F, gD, O, q, 7, 16, rnd(sd), .4, at) > 0 ? 0 : 1;
#elif Q_SHADOW >= 2
    vis = occluded(S, O, q, .01, 700) ? 0 : 1;
#endif
  } else if (wsum > 1e-4) { float3 q = pickPos + (float3(rnd(sd), rnd(sd), rnd(sd)) * 2 - 1) * sSize * .7 - O; float d = length(q); q /= d; 
#if Q_SHADOW == 1
    uint2 at; vis = dot(q, g.N) <= 0 ? 0 : ssTrace(F, gD, O, q, min(d * .8, 5.0), 14, rnd(sd), .35, at) > 0 ? 0 : 1;
#elif Q_SHADOW >= 2
    vis = dot(q, g.N) <= 0 ? 0 : occluded(S, O, q, .01, max(d - sSize - .35, .02)) ? 0 : 1;
#endif
#if Q_SHADOW >= 3
    q = pickPos + (float3(rnd(sd), rnd(sd), rnd(sd)) * 2 - 1) * sSize * .7 - O; d = length(q); q /= d; vis = .5 * vis + (dot(q, g.N) <= 0 ? 0 : occluded(S, O, q, .01, max(d - sSize - .35, .02)) ? 0 : .5);
#endif
  }
  float ao = -1;
#if Q_AO == 0
  ao = 1;
#else
  if (Q_AO == 3 || ((id.x + id.y + F.frame) & 1)) { float2 u = float2(rnd(sd), rnd(sd)); float r = sqrt(u.x), ph = 6.28318 * u.y; float3 d = MUL(basis(g.N), float3(r * cos(ph), r * sin(ph), sqrt(1 - u.x))); 
#if Q_AO == 1
    uint2 at; float R = 1.6, t = ssTrace(F, gD, O, d, R, 7, rnd(sd), .5, at); ao = t > 0 ? sqrt(saturate(t / R)) : 1; }
#else
    float R = 2.6; Hit h = traceClosest(S, O, d, .01, R); ao = h.hit ? sqrt(saturate(h.t / R)) : 1; }
#endif
#endif
  oD.write(float4(sum, 1), id); oV.write(float4(vis, ao < 0 ? 0 : ao * .9 + .1, 0, 0), id); } // 0 marks a pixel without an AO sample
inline float2 readVis(texture2d<float> t, uint2 p) { float2 v = t.read(p).xy; v.y = v.y < .05 ? -1 : (v.y - .1) / .9; return v; }

// One GGX-distributed reflection ray per pixel, shaded with the same materials as the raster pass.
kernel void traceReflect(uint2 at0 [[thread_position_in_grid]], constant uint& part [[buffer(8)]], SCENE_PARAMS, GB_PARAMS, texture2d<float, access::write> oR [[texture(12)]], texture2d<float> last [[texture(13)]]) {
  uint2 id = chess(at0, part, F.frame); if (any(float2(id) >= F.res)) return; SCENE; GB g = readG(F, id, gA, gN, gM, gD); if (g.sky) { oR.write(0, id); return; } float rough = g.coat > .5 ? min(g.rough, .045) : g.rough; float3 R0 = reflect(-g.V, g.N);
  if (Q_REFL == 0 || rough > Q_ROUGH) { oR.write(float4(shEval(probe(S, g.P + g.N * 1.2), R0, 1.15), 3), id); return; }
#if Q_REFL == 2
  if (F.reset == 0 && g.coat < .5 && ((id.x + id.y + F.frame) & 1)) { oR.write(float4(0, 0, 0, -1), id); return; } // every other pixel each frame; the temporal pass fills the gaps. Not on cars: their image moves too much
#endif
  uint sd = pcg(id.x * 7 + id.y * 8191 + F.frame * 2654435761u); float2 u = float2(fract(ign(float2(id), F.frame)), fract(ign(float2(id.yx) + 37.7, F.frame + 17))); u.x = fract(u.x + rnd(sd) * .05); float a = sq(rough); float3 dir = R0;
  if (rough > .03) { float3x3 B = basis(g.N); float3 v = float3(dot(g.V, B[0]), dot(g.V, B[1]), dot(g.V, B[2])); float3 vh = normalize(float3(a * v.xy, max(v.z, .001))); float ph = 6.28318 * u.y, z = (1 - u.x * .92) * (1 + vh.z) - vh.z, st = sqrt(saturate(1 - z * z)); float3 h = float3(st * cos(ph), st * sin(ph), z) + vh; h = normalize(float3(a * h.xy, max(h.z, 0.0))); dir = reflect(-g.V, MUL(B, h)); if (dot(dir, g.N) < .01) dir = R0; }
  float3 O = g.P + g.N * (.012 + g.z * .0007); if (dir.y < 0 && g.N.y > .9) dir.y = -dir.y;
#if Q_REFL == 1
  { uint2 at; float t = ssTrace(F, gD, O, dir, min(8 + g.z * 1.5, 120.0), 28, rnd(sd), .12 + g.z * .012, at); float3 c = shEval(probe(S, g.P + g.N * 1.2), dir, 1.15); if (dir.y > 0) c = mix(c, sky(S, dir), smoothstep(.05, .5, dir.y) * .6); float tt = 60;
    if (t > 0) { float2 u = (float2(at) + .5) / F.res; float3 hp = O + dir * t; float4 q = MUL(F.prevViewProjNJ, float4(hp, 1)); float2 pu = q.xy / q.w * float2(.5, -.5) + .5; float e = saturate(min(min(u.x, 1 - u.x), min(u.y, 1 - u.y)) * 9); if (all(pu > 0) && all(pu < 1) && F.reset == 0) { float3 s = last.read(uint2(pu * F.res)).rgb; c = mix(c, min(s, 30.0), e); tt = t; } } oR.write(float4(c, tt), id); return; }
#endif
  Hit h = traceClosest(S, O, dir, .01, 1800); float3 c; float t = 1800; if (h.hit) { t = h.t; HitInfo H = fetchHit(S, h, O, dir, S.F.camUp.w * 2 / F.res.y * (1 + rough * 14)); H.I.fp += g.z * F.camUp.w * 2 / F.res.y + t * rough * rough * .5; c = shadeHit(S, H, Q_REFL >= 3 ? 10 : 5, true); c = mix(fogColor(S, dir), c, hazeT(S, O.y, O.y + dir.y * t, t, .00105)); } else c = mix(fogColor(S, dir), sky(S, dir), smoothstep(.0, .25, dir.y)); float l = lum(c), mx = rough < .08 ? 30.0 : 9.0; if (l > mx) c *= mx / l; oR.write(float4(c, t), id); }

inline float3 clipBox(float3 c, float3 lo, float3 hi) { float3 m = (lo + hi) * .5, e = (hi - lo) * .5 + 1e-4, d = c - m; float3 q = abs(d / e); float k = max(q.x, max(q.y, q.z)); return k > 1 ? m + d / k : c; }
kernel void temporal(uint2 id [[thread_position_in_grid]], constant Frame& F [[buffer(0)]], GB_PARAMS, texture2d<float> motion [[texture(12)]], texture2d<float> inV [[texture(13)]], texture2d<float> inR [[texture(14)]], texture2d<float> hV [[texture(15)]], texture2d<float> hR [[texture(16)]], texture2d<float> pN [[texture(17)]], depth2d<float> pD [[texture(18)]], texture2d<float, access::write> oV [[texture(19)]], texture2d<float, access::write> oR [[texture(20)]]) {
  if (any(float2(id) >= F.res)) return; GB g = readG(F, id, gA, gN, gM, gD); if (g.sky) { oV.write(float4(1, 1, 0, 0), id); oR.write(0, id); return; } int2 mx = int2(F.res) - 1;
  float2 uv = (float2(id) + .5 - F.jitter * 0) / F.res, pu = uv + motion.read(id).xy; float4 cR = inR.read(id); float2 cV = readVis(inV, id); float rough = g.coat > .5 ? .045 : g.rough; float len = 0; float4 hv = 0, hr = 0; float2 sc = F.res / F.texRes;
  bool ok = F.reset == 0 && all(pu > 0) && all(pu < 1); if (ok) { uint2 pp = uint2(min(pu * F.res, F.res - 1)); float zd = F.nearZ / max(pD.read(pp), 1e-7); float3 pn = octDec(pN.read(pp).xy); ok = abs(zd - g.z) < .06 * g.z + .12 && dot(pn, g.N) > .75; }
  float3 lo = 1e9, hi = -1e9, m1 = 0, m2 = 0; float nr = 0, dist = 0; bool gap = cR.w < 0; float3 nearC = 0; float nearW = 0; float2 v1 = 0, v2 = 0; float na = 0; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { uint2 q = uint2(clamp(int2(id) + int2(x, y), int2(0), mx)); float4 q4 = inR.read(q); if (q4.w >= 0) { float3 c = q4.rgb / (1 + lum(q4.rgb)); m1 += c; m2 += c * c; nr++; if (gap && abs(F.nearZ / max(gD.read(q), 1e-7) - g.z) < .05 * g.z + .05) { nearC += c; dist += q4.w; nearW++; } } float2 v = readVis(inV, q); if (v.y < 0) v.y = 0; else na++; v1 += v; v2 += v * v; } nr = max(nr, 1.0); m1 /= nr; if (gap) { float3 c = nearW > 0 ? nearC / nearW : m1; cR = float4(c / max(1 - lum(c), .02), nearW > 0 ? dist / nearW : 3); } float3 sg = sqrt(max(m2 / nr - m1 * m1, 0.0)); lo = m1 - sg * 1.6 - .004; hi = m1 + sg * 1.6 + .004; float2 nn = float2(9, max(na, 1.0)); v1 /= nn; float2 vs = sqrt(max(v2 / nn - v1 * v1, 0.0)); if (cV.y < 0) cV.y = v1.y;
  if (ok) { hv = hV.sample(sClamp, pu * sc, level(0)); len = hv.z; }
  float a = 1 / (min(len, 24.0) + 1); float2 rv = ok ? mix(clamp(hv.xy, v1 - vs * 2.2 - .02, v1 + vs * 2.2 + .02), cV, max(a, .05)) : cV; oV.write(float4(rv, ok ? min(len + 1, 32.0) : 1, 0), id);
  // Reflections move with the reflected image, not the surface: reproject the virtual hit point for smooth materials.
  float2 ru = pu; bool rok = ok; if (rough < .35 && F.reset == 0) { float3 vp = g.P - g.V * min(cR.w, 400.0); float4 c = MUL(F.prevViewProjNJ, float4(vp, 1)), c0 = MUL(F.viewProjNJ, float4(vp, 1)); float2 d = c.xy / c.w * float2(.5, -.5) - c0.xy / c0.w * float2(.5, -.5); float k = smoothstep(.35, .12, rough); float2 obj = motion.read(id).xy; bool moving = g.coat > .5; if (!moving) ru = uv + mix(obj, d, k); rok = all(ru > 0) && all(ru < 1); if (rok) { uint2 q = uint2(min(ru * F.res, F.res - 1)); float3 pn = octDec(pN.read(q).xy); rok = dot(pn, g.N) > .7; } }
  float3 cc = cR.rgb / (1 + lum(cR.rgb)); float3 rr = cc; float rt = cR.w; if (rok) { hr = hR.sample(sClamp, ru * sc, level(0)); const bool alone = gap && nearW == 0; float3 hc = hr.rgb / (1 + lum(hr.rgb)); if (!alone) hc = clipBox(hc, lo, hi); /* alone: a gap in something one pixel thin, its neighbours show other things, so the history stands */ float ar = max(1 / (min(len, 20.0) + 1), mix(.14, .05, saturate(rough * 5))); if (alone) ar = 0; else if (gap && len > 0) ar *= len > 3 ? .4 : .6; rr = mix(hc, cc, ar); rt = mix(hr.w, cR.w, ar); } oR.write(float4(rr / max(1 - lum(rr), .02), rt), id); }

inline float3 pixelRay(constant Frame& F, float2 p, float2 k) { float2 n = float2(p.x * k.x - 1, 1 - p.y * k.y); return F.camFwd.xyz + F.camRight.xyz * (n.x * F.camRight.w) + F.camUp.xyz * (n.y * F.camUp.w); }
constant half2 POI[8] = {{-.326,-.406},{-.840,-.074},{-.203,.621},{.962,-.195},{.473,-.480},{.519,.767},{.185,-.893},{-.792,.498}};
kernel void spatial(uint2 id [[thread_position_in_grid]], constant Frame& F [[buffer(0)]], GB_PARAMS, texture2d<float> iV [[texture(12)]], texture2d<float> iR [[texture(13)]], texture2d<float, access::write> oV [[texture(14)]], texture2d<float, access::write> oR [[texture(15)]]) {
  if (any(float2(id) >= F.res)) return; float dc = gD.read(id); float4 v = iV.read(id), r = iR.read(id); if (dc <= 0) { oV.write(v, id); oR.write(r, id); return; }
  float3 N = octDec(gN.read(id).xy); float2 m = gM.read(id).xy; float z0 = F.nearZ / dc, rough = m.y > .5 ? .045 : m.x, len = v.z; float2 k = 2 / F.res; float3 P0 = pixelRay(F, float2(id) + .5, k) * z0; float pd = dot(P0, N), iw = 1 / (.02 + z0 * .004);
  float an = ign(float2(id), F.frame) * 6.28318, cs = cos(an), sn = sin(an); float rv = mix(10, 4, saturate(len / 16)), rr = rough < .032 || rough > Q_ROUGH ? 0 : clamp(rough * 34 * saturate(r.w / (r.w * .4 + z0 * .25 + .3)), .6, 15.0) * mix(1.6, 1.0, saturate(len / 10)); float ne = mix(90.0, 14.0, saturate(rough * 2.5));
  float2 sv = v.xy; float wv = 1, wr = 1; float3 sr = r.rgb / (1 + lum(r.rgb)); int2 mx = int2(F.res) - 1;
  int nv = len > 10 ? 4 : 8, nr = rr <= 0 ? 0 : rough < .12 ? 5 : 8; // fewer taps once history has converged, none for probe-lit rough walls
  for (int i = 0; i < max(nv, nr); i++) { float2 p = float2(POI[i]), o = float2(p.x * cs - p.y * sn, p.x * sn + p.y * cs); uint2 q; float d, w; if (i < nv) { q = uint2(clamp(int2(float2(id) + .5 + o * rv), int2(0), mx)); d = abs(dot(pixelRay(F, float2(q) + .5, k), N) * (F.nearZ / max(gD.read(q), 1e-7)) - pd) * iw; w = saturate(1 - d * .5) * step(.8, dot(octDec(gN.read(q).xy), N)); sv += iV.read(q).xy * w; wv += w; }
    if (i < nr) { q = uint2(clamp(int2(float2(id) + .5 + o * rr * float2(.75, 1.25)), int2(0), mx)); d = abs(dot(pixelRay(F, float2(q) + .5, k), N) * (F.nearZ / max(gD.read(q), 1e-7)) - pd) * iw; float2 qm = gM.read(q).xy; float qr = qm.y > .5 ? .045 : qm.x; w = saturate(1 - d * .5) * exp(-abs(qr - rough) * 14 - (1 - saturate(dot(octDec(gN.read(q).xy), N))) * ne); float3 c = iR.read(q).rgb; sr += c / (1 + lum(c)) * w; wr += w; } }
  oV.write(float4(sv / wv, len, 0), id); sr /= wr; oR.write(float4(sr / max(1 - lum(sr), .02), r.w), id); }

// ------------------------------------------------------------ volumetric light in rain haze
inline float froxZ(float k) { return .6 * pow(FROX_FAR / .6, k); }
inline float froxK(float z) { return log(max(z, .6) / .6) / log(FROX_FAR / .6); }
inline float hg(float c, float g) { return (1 - g * g) / (12.566 * pow(1 + g * g - 2 * g * c, 1.5)); }
kernel void fogInject(uint3 id [[thread_position_in_grid]], SCENE_PARAMS, texture3d<float, access::write> O [[texture(8)]], texture3d<float> H [[texture(9)]]) {
  if (F.reset == 0 && ((id.x + id.y + id.z + F.frame) & 1)) { // every other cell only carries its history forward
    float3 u = (float3(id) + .5) / float3(FROX_X, FROX_Y, FROX_Z); float z = froxZ(u.z); float2 n = u.xy * float2(2, -2) + float2(-1, 1); float4 p = MUL(F.prevViewProjNJ, float4(F.camPos.xyz + (F.camFwd.xyz + F.camRight.xyz * n.x * F.camRight.w + F.camUp.xyz * n.y * F.camUp.w) * z, 1)); if (p.w > .6) { float3 pu = float3(p.xy / p.w * float2(.5, -.5) + .5, froxK(p.w)); if (all(pu > 0) && all(pu < 1)) { O.write(H.sample(sClamp, pu), id); return; } } }
  SCENE; float j = ign(float2(id.xy), F.frame); float3 uvw = (float3(id) + float3(.5, .5, j)) / float3(FROX_X, FROX_Y, FROX_Z); float z = froxZ(uvw.z); float2 n = uvw.xy * float2(2, -2) + float2(-1, 1); float3 dir = F.camFwd.xyz + F.camRight.xyz * n.x * F.camRight.w + F.camUp.xyz * n.y * F.camUp.w; float3 P = F.camPos.xyz + dir * z; float3 V = -normalize(dir); float t = F.camPos.w;
  float rel = P.y - floorY(S, P), nz = texA.sample(sRepeatT, P.xz * .018 + t * float2(.012, .005) + P.y * .011, 6, level(1)).r; float dens = (.0022 + .0052 * exp(-max(rel, 0.0) * .22)) * (.5 + nz) * F.weather.y; if (rel < -3) dens = 0;
#if Q_GRID > 0 // weather volumes: banks of haze some hundred metres wide that drift with the wind
  { float w = texA.sample(sRepeatT, P.xz * .0011 + t * float2(.0009, .0004), 6, level(2)).r; dens *= .30 + 1.7 * smoothstep(.34, .70, w); }
#endif
#if Q_GRID > 1
  { float w = texA.sample(sRepeatT, P.xz * .0052 - t * float2(.0016, -.0011) + P.y * .0035, 6, level(1)).g; dens *= .55 + .9 * smoothstep(.25, .75, w); }
#endif
    SH s = probe(S, P); float3 L0 = max(float3(s.r.x, s.g.x, s.b.x), 0.0) * .55 + .006;
  const device LightCell& c = cellAt(S, P); for (uint i = 0; i < min(CELL_N(c), 10u); i++) { float3 L; float d; float on = lampOn(F, lights[CELL_I(c, i)]); if (on < .01) continue; float3 r = lightAt(lights[CELL_I(c, i)], P, L, d) * on; L0 += r * hg(dot(-L, V), .45); } for (uint i = 0; i < F.numDynLights; i++) { float3 L; float d; float3 r = lightAt(dyn[i], P, L, d); if (lum(r) > .002) { L0 += r * hg(dot(-L, V), .45) * .5; } }
  if (F.keyCol.g > .02 && F.sun.y > -.05) { float ph = hg(dot(F.key.xyz, -V), mix(.62, .52, smoothstep(.1, .4, F.sun.y))) + .35 * hg(dot(F.key.xyz, -V), .12), v = 1; if (!Q_RAYS) v = smoothstep(.12, .50, skySeen(S, P).x); else if (z < 140) v = occluded(S, P, F.key.xyz, .05, 180) ? 0 : 1; if (v > 0) L0 += F.keyCol.rgb * ph * cloudShade(S, P); } // beams between trees and buildings
  float4 o = float4(min(L0, 14.0) * dens, dens); float4 pc = MUL(F.prevViewProjNJ, float4(P, 1)); if (F.reset == 0 && pc.w > .6) { float3 pu = float3(pc.xy / pc.w * float2(.5, -.5) + .5, froxK(pc.w)); if (all(pu > 0) && all(pu < 1)) o = mix(H.sample(sClamp, pu), o, .17); } O.write(o, id); }
kernel void fogIntegrate(uint2 id [[thread_position_in_grid]], texture3d<float> I [[texture(8)]], texture3d<float, access::write> O [[texture(9)]], constant Frame& F [[buffer(0)]]) {
  float2 n = (float2(id) + .5) / float2(FROX_X, FROX_Y) * 2 - 1; float dl = length(float3(n.x * F.camRight.w, n.y * F.camUp.w, 1)); float3 L = 0; float T = 1; for (uint k = 0; k < FROX_Z; k++) { float ds = (froxZ(float(k + 1) / FROX_Z) - froxZ(float(k) / FROX_Z)) * dl; float4 s = I.read(uint3(id, k)); float t = exp(-s.a * ds); L += T * s.rgb * (1 - t) / max(s.a, 1e-6); T *= t; O.write(float4(L, T), uint3(id, k)); } }

kernel void composite(uint2 id [[thread_position_in_grid]], SCENE_PARAMS, GB_PARAMS, texture2d<float> gE [[texture(12)]], texture2d<float> D [[texture(13)]], texture2d<float> Vt [[texture(14)]], texture2d<float> R [[texture(15)]], texture3d<float> fog [[texture(16)]], texture2d<float, access::write> O [[texture(17)]]) {
  if (any(float2(id) >= F.res)) return; SCENE; GB g = readG(F, id, gA, gN, gM, gD); float2 uv = (float2(id) + .5) / F.res; float3 c;
  if (g.sky) { float2 n = uv * float2(2, -2) + float2(-1, 1); float3 d = normalize(F.camFwd.xyz + F.camRight.xyz * n.x * F.camRight.w + F.camUp.xyz * n.y * F.camUp.w); c = mix(fogColor(S, d), skyX(S, d, true), smoothstep(-.02, mix(.22, .05, F.sun.w), d.y)); if (F.keyCol.g > .001) { float m = dot(d, F.key.xyz), cl = F.sun.w > 0 || F.weather.w < .7 ? 1 - .93 * cloudMap(S, d, true).x : .05; bool moon = F.sun.y < -.05; float disc = smoothstep(cos(F.key.w * 1.15), cos(F.key.w), m); if (moon) c += disc * cl * float3(.95, .97, 1) * .9 * (.7 + .3 * texA.sample(sRepeatT, d.xy * 3.1, 6, level(2)).r) + pow(saturate(m), 900.0) * .05 * cl; else c += F.keyCol.rgb * cl * (disc * 28 + pow(saturate(m), 1800.0) * 2.2 + pow(saturate(m), 160.0) * .16) * mix(1.0, .02, smoothstep(.62, .95, F.weather.w)); } 
    if (d.y > .02 && F.weather.w < .7 && F.cloudCol.w > .01) { float3 q = d * 210; int3 k = int3(floor(q)); float r = h21(k.xy, uint(k.z + 999)); float b = r > .985 ? smoothstep(.42, .05, length(q - float3(k) - .5)) * (r - .985) * 66 : 0; c += b * .11 * F.cloudCol.w * saturate(d.y * 5) * saturate(1 - F.weather.w * 1.4); }
    float4 f = Q_FOG ? fog.sample(sClamp, float3(uv, .97)) : float4(0, 0, 0, 1); float thick = saturate((F.weather.y - 1.2) * .2); c = mix(c, fogColor(S, d), thick * exp(-max(d.y, 0.0) * 5)); c = c * mix(1.0, f.a, mix(.5, 1.0, thick)) + f.rgb * mix(.7, 1.0, thick); }
  else { float2 v = Vt.read(id).xy; float3 dl = D.read(id).rgb; float4 r = R.read(id); float ao = min(v.y, g.ao); float3 amb = irradiance(S, g.P, g.N) + float3(.42, .50, .75) * F.weather.z * (.35 + .65 * saturate(g.N.y)) * .5; float3 own = gE.read(id).rgb; if (F.loose.z > .5) { float day = 1 - saturate(F.cloudCol.w); amb *= 1 - .45 * day; own *= 1 - .5 * day; } // the dashcam: deep shade by day, and signs that daylight beats
#if Q_CAUSTICS // light thrown up by the waves onto walls, piers and the undersides of bridges
    float sea = columnAt(S, g.P.xz + g.N.xz * 6).x; if (sea < -1.6 && g.P.y > sea - 2 && g.P.y < 14 && g.N.y < .35) { float2 q = g.P.xz * .16 + g.P.y * float2(.11, .07); float t = F.camPos.w; float a = S.texN.sample(sRepeatT, q + t * float2(.021, .013), 7, level(1)).b, b = S.texN.sample(sRepeatT, q * 1.31 - t * float2(.017, .019), 7, level(1)).b; float k = pow(saturate(1 - abs(a - b) * 5), 6.0); amb *= 1 + k * 3.2 * smoothstep(14, -2, g.P.y) * smoothstep(-1.6, -2.4, sea); }
#endif
    float3 diff = g.albedo * (1 - g.metal); float nv = saturate(dot(g.N, g.V)); float rough = g.coat > .5 ? .045 : g.rough; float3 F0 = mix(float3(g.coat > .5 ? .045 : mix(.04, .025, g.wet)), g.albedo, g.metal);
    float4 k = rough * float4(-1, -.0275, -.572, .022) + float4(1, .0425, 1.04, -.04); float a004 = min(k.x * k.x, exp2(-9.28 * nv)) * k.x + k.y; float2 ab = float2(-1.04, 1.04) * a004 + k.zw; float3 sp = F0 * ab.x + ab.y; float3 aoC = ao / (1 - .5 * g.albedo * (1 - ao)); c = diff * amb * aoC * (1 - sp) + dl * v.x + r.rgb * sp * mix(ao, 1.0, saturate(1 - rough * 1.6)) + own; if (g.coat > .5) c += g.albedo * .28 * shEval(probe(S, g.P + g.N * 1.2), reflect(-g.V, g.N), .8) * ao;
    float dist = length(g.P - F.camPos.xyz); float3 dir = -g.V; float4 f = Q_FOG ? fog.sample(sClamp, float3(uv, froxK(g.z) - .5 / FROX_Z)) : float4(0, 0, 0, 1); float ext = max(dist - FROX_FAR, 0.0); c = mix(fogColor(S, dir), c, hazeT(S, F.camPos.y, g.P.y, ext, .00125)); c = c * f.a + f.rgb; } // the distant haze lies behind the near haze
  if (F.debugView == 1) c = g.albedo; if (F.debugView == 2) c = g.N * .5 + .5; if (F.debugView == 3) c = Vt.read(id).x; if (F.debugView == 4) c = Vt.read(id).y; if (F.debugView == 5) c = R.read(id).rgb; if (F.debugView == 6) c = D.read(id).rgb; if (F.debugView == 7) c = irradiance(S, g.P, g.N); if (F.debugView == 8) c = g.rough; O.write(float4(min(c, 400.0), 1), id); }
