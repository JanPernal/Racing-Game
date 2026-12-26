#include "geometry.h"
#include <atomic>
#include <thread>

uint32_t packNormal(f3 n) {
  n /= (fabsf(n.x) + fabsf(n.y) + fabsf(n.z) + 1e-9f);
  float x = n.x, y = n.z;
  if (n.y < 0) { float ox = x; x = (1 - fabsf(y)) * (ox >= 0 ? 1 : -1); y = (1 - fabsf(ox)) * (y >= 0 ? 1 : -1); }
  int16_t a = int16_t(lrintf(clampf(x, -1, 1) * 32767)), b = int16_t(lrintf(clampf(y, -1, 1) * 32767));
  return uint32_t(uint16_t(a)) | (uint32_t(uint16_t(b)) << 16);
}
uint32_t rgba(float r, float g, float b, float a) {
  auto q = [](float x) { return uint32_t(lrintf(clampf(x, 0, 1) * 255)); };
  return q(r) | q(g) << 8 | q(b) << 16 | q(a) << 24;
}
void lampPost(Mesh& M, const Xf& t, float reach, float h, f3 col, int lod) {
  const int n = lod ? 4 : 10; M.set(M_METAL, 0, rgba(.16, .17, .18)); M.cyl(t.pt(0, 0, 0), t.pt(0, h - .6f, 0), .10f, .065f, n, false); if (!lod) M.cyl(t.pt(0, 0, 0), t.pt(0, .9f, 0), .15f, .13f, 10);
  M.tube({t.pt(0, h - .6f, 0), t.pt(0, h - .15f, reach * .15f), t.pt(0, h + .05f, reach * .45f), t.pt(0, h + .1f, reach)}, .05f, lod ? 4 : 8); M.box(t, V3(0, h + .1f, reach + .35f), V3(.17f, .07f, .5f)); M.set(M_EMISSIVE, 110, rgba(col)); M.box(t, V3(0, h + .02f, reach + .35f), V3(.13f, .015f, .42f)); }
Xf frameFrom(f3 o, f3 d) { Xf t; t.o = o; d.y = 0; t.z = norm(d); t.x = simd_cross(t.y, t.z); return t; }

uint32_t Mesh::vert(f3 p, f3 n, f2 uv) { v.push_back({{p.x, p.y, p.z}, packNormal(n), uv, mat, col}); return uint32_t(v.size() - 1); }
void Mesh::quad(f3 a, f3 b, f3 c, f3 d, f2 ua, f2 ub, f2 uc, f2 ud) {
  f3 n = norm(simd_cross(b - a, d - a)); if (simd_length(simd_cross(b - a, d - a)) < 1e-10f) n = norm(simd_cross(c - b, d - b));
  uint32_t o = vert(a, n, ua); vert(b, n, ub); vert(c, n, uc); vert(d, n, ud); tri(o, o + 1, o + 2); tri(o, o + 2, o + 3);
}
void Mesh::quad(f3 a, f3 b, f3 c, f3 d) {
  float w = simd_length(b - a), h = simd_length(d - a);
  quad(a, b, c, d, V2(0, 0), V2(w, 0), V2(w, h), V2(0, h));
}
void Mesh::box(const Xf& t, f3 c, f3 h, int skip) {
  auto P = [&](float x, float y, float z) { return t.pt(c.x + x * h.x, c.y + y * h.y, c.z + z * h.z); };
  if (!(skip & 1)) quad(P(-1, -1, -1), P(-1, -1, 1), P(-1, 1, 1), P(-1, 1, -1));
  if (!(skip & 2)) quad(P(1, -1, 1), P(1, -1, -1), P(1, 1, -1), P(1, 1, 1));
  if (!(skip & 4)) quad(P(-1, -1, -1), P(1, -1, -1), P(1, -1, 1), P(-1, -1, 1));
  if (!(skip & 8)) quad(P(-1, 1, 1), P(1, 1, 1), P(1, 1, -1), P(-1, 1, -1));
  if (!(skip & 16)) quad(P(1, -1, -1), P(-1, -1, -1), P(-1, 1, -1), P(1, 1, -1));
  if (!(skip & 32)) quad(P(-1, -1, 1), P(1, -1, 1), P(1, 1, 1), P(-1, 1, 1));
}
void Mesh::boxM(const Xf& t, f3 c, f3 h, uint32_t sm, uint32_t tm, uint32_t p, uint32_t co) {
  set(sm, p, co); box(t, c, h, 4 | 8); set(tm, p, co); box(t, c, h, 1 | 2 | 4 | 16 | 32);
}
void Mesh::cyl(f3 a, f3 b, float ra, float rb, int n, bool caps) {
  f3 d = b - a; float L = simd_length(d); d = norm(d);
  f3 u = norm(simd_cross(fabsf(d.y) < 0.9f ? V3(0, 1, 0) : V3(1, 0, 0), d)), w = simd_cross(d, u);
  uint32_t o = uint32_t(v.size());
  for (int k = 0; k <= n; k++) {
    float an = 2 * PI * k / n; f3 r = u * cosf(an) + w * sinf(an); f3 nn = norm(r * L + d * (ra - rb));
    vert(a + r * ra, nn, {k * 2 * PI * ra / n, 0}); vert(b + r * rb, nn, {k * 2 * PI * ra / n, L});
  }
  for (int k = 0; k < n; k++) { uint32_t q = o + k * 2; tri(q, q + 2, q + 3); tri(q, q + 3, q + 1); }
  if (caps) for (int e = 0; e < 2; e++) {
    f3 c = e ? b : a, nn = e ? d : -d; float r = e ? rb : ra; if (r < 1e-4f) continue;
    uint32_t c0 = vert(c, nn, {0, 0});
    for (int k = 0; k <= n; k++) { float an = 2 * PI * k / n; f3 q = u * cosf(an) + w * sinf(an); vert(c + q * r, nn, {cosf(an) * r, sinf(an) * r}); }
    for (int k = 0; k < n; k++) e ? tri(c0, c0 + 1 + k, c0 + 2 + k) : tri(c0, c0 + 2 + k, c0 + 1 + k);
  }
}
void Mesh::tube(const std::vector<f3>& p, float r, int n) { for (size_t k = 0; k + 1 < p.size(); k++) cyl(p[k], p[k + 1], r, r, n, false); }
void Mesh::sphere(f3 c, f3 r, int n) {
  uint32_t o = uint32_t(v.size()); int m = n / 2;
  for (int j = 0; j <= m; j++) for (int k = 0; k <= n; k++) {
    float a = 2 * PI * k / n, b = PI * j / m; f3 d = V3(sinf(b) * cosf(a), cosf(b), sinf(b) * sinf(a));
    vert(c + d * r, norm(d / r), {float(k) / n, float(j) / m});
  }
  for (int j = 0; j < m; j++) for (int k = 0; k < n; k++) { uint32_t a = o + j * (n + 1) + k, b = a + n + 1; tri(a, a + 1, b + 1); tri(a, b + 1, b); }
}
void Mesh::lathe(const Xf& t, const std::vector<f2>& pr, int n, const std::function<void(int)>& matFor) {
  for (size_t s = 0; s + 1 < pr.size(); s++) {
    if (matFor) matFor(int(s));
    f2 a = pr[s], b = pr[s + 1]; f2 d = b - a; float l = simd_length(d); if (l < 1e-6f) continue;
    f2 nn = {-d.y / l, d.x / l}; // outward for profiles listed with x increasing
    uint32_t o = uint32_t(v.size());
    for (int k = 0; k <= n; k++) {
      float an = 2 * PI * k / n, c = cosf(an), si = sinf(an);
      f3 N = t.dir(norm(V3(nn.x, nn.y * c, nn.y * si)));
      vert(t.pt(a.x, a.y * c, a.y * si), N, {float(k) / n, a.y}); vert(t.pt(b.x, b.y * c, b.y * si), N, {float(k) / n, b.y});
    }
    for (int k = 0; k < n; k++) { uint32_t q = o + k * 2; tri(q, q + 1, q + 3); tri(q, q + 3, q + 2); }
  }
}
f3 unpackNormal(uint32_t p) {
  float x = int16_t(p & 0xffff) / 32767.f, z = int16_t(p >> 16) / 32767.f; float y = 1 - fabsf(x) - fabsf(z);
  if (y < 0) { float ox = x; x = (1 - fabsf(z)) * (ox >= 0 ? 1 : -1); z = (1 - fabsf(ox)) * (z >= 0 ? 1 : -1); }
  return norm(V3(x, y, z));
}
void Mesh::append(const Mesh& m, const Xf& t) {
  uint32_t o = uint32_t(v.size());
  for (Vertex q : m.v) { f3 p = t.pt(q.pos.x, q.pos.y, q.pos.z); q.pos = {p.x, p.y, p.z}; q.normal = packNormal(t.dir(unpackNormal(q.normal))); v.push_back(q); }
  for (uint32_t k : m.i) i.push_back(o + k);
  for (size_t k = 0; k < m.cls.size(); k++) cls.push_back(std::max(m.cls[k], curCls));
}

template <class Fn> static void parallelFor(size_t n, const Fn& fn) { std::atomic<size_t> next{0}; auto run = [&] { for (size_t i; (i = next++) < n;) fn(i); }; std::vector<std::thread> w; for (unsigned k = std::max(1u, std::thread::hardware_concurrency()); --k;) w.emplace_back(run); run(); for (auto& t : w) t.join(); }
Mesh meshSdf(const std::function<float(f3)>& sdf, f3 lo, f3 hi, float cell, bool mir) {
  int nx = int((hi.x - lo.x) / cell) + 2, ny = int((hi.y - lo.y) / cell) + 2, nz = int((hi.z - lo.z) / cell) + 2;
  if (mir) lo.x = -cell * 1.0f; // one cell across the mirror plane so the halves meet exactly at x = 0
  std::vector<float> g(size_t(nx) * ny * nz); float* G = g.data();
  auto id = [=](int x, int y, int z) { return size_t(z) * ny * nx + size_t(y) * nx + x; };
  auto P = [=](float x, float y, float z) { return V3(lo.x + x * cell, lo.y + y * cell, lo.z + z * cell); };
  const auto* F = &sdf;
  parallelFor(size_t(nz), [=](size_t z) { for (int y = 0; y < ny; y++) for (int x = 0; x < nx; x++) G[id(x, y, int(z))] = (*F)(P(x, y, z)); });
  Mesh m; std::vector<uint32_t> vi(g.size(), ~0u); std::vector<f3> pos;
  for (int z = 0; z + 1 < nz; z++) for (int y = 0; y + 1 < ny; y++) for (int x = 0; x + 1 < nx; x++) {
    float c[8]; int in = 0; for (int k = 0; k < 8; k++) { c[k] = G[id(x + (k & 1), y + (k >> 1 & 1), z + (k >> 2))]; in += c[k] < 0; }
    if (!in || in == 8) continue;
    f3 s = V3(0, 0, 0); int n = 0;
    static const int E[12][2] = {{0,1},{2,3},{4,5},{6,7},{0,2},{1,3},{4,6},{5,7},{0,4},{1,5},{2,6},{3,7}};
    for (auto& e : E) { float a = c[e[0]], b = c[e[1]]; if ((a < 0) == (b < 0)) continue; float t = a / (a - b);
      f3 pa = V3(e[0] & 1, e[0] >> 1 & 1, e[0] >> 2), pb = V3(e[1] & 1, e[1] >> 1 & 1, e[1] >> 2); s += pa + (pb - pa) * t; n++; }
    s /= n; f3 p = P(x + s.x, y + s.y, z + s.z); if (mir && x == 0) p.x = 0;
    vi[id(x, y, z)] = uint32_t(pos.size()); pos.push_back(p);
  }
  std::vector<f3> nrm(pos.size()); f3 *N = nrm.data(), *Q = pos.data(); float h = cell * 0.75f;
  parallelFor(pos.size() / 256 + 1, [&](size_t b) { for (size_t k = b * 256; k < std::min(pos.size(), (b + 1) * 256); k++) {
    // pull the vertex onto the true surface, then take the analytic-ish gradient
    f3 p = Q[k], n = V3(0, 1, 0);
    for (int it = 0; it < 2; it++) { float d = (*F)(p);
      f3 gr = V3((*F)(p + V3(h, 0, 0)) - (*F)(p - V3(h, 0, 0)), (*F)(p + V3(0, h, 0)) - (*F)(p - V3(0, h, 0)), (*F)(p + V3(0, 0, h)) - (*F)(p - V3(0, 0, h))) / (2 * h);
      float l = simd_length(gr); n = norm(gr); if (l > 0.2f) p -= n * clampf(d / l, -cell * .5f, cell * .5f); if (mir && Q[k].x == 0) p.x = 0; }
    if (mir && Q[k].x == 0) { n.x = 0; n = norm(n); }
    Q[k] = p; N[k] = n; } });
  int half = int(pos.size());
  for (int k = 0; k < half; k++) m.vert(pos[k], nrm[k], {0, 0});
  if (mir) for (int k = 0; k < half; k++) m.vert(V3(-pos[k].x, pos[k].y, pos[k].z), V3(-nrm[k].x, nrm[k].y, nrm[k].z), {0, 0});
  auto face = [&](uint32_t a, uint32_t b, uint32_t c, uint32_t d, bool flip) {
    if (a == ~0u || b == ~0u || c == ~0u || d == ~0u) return; if (flip) std::swap(b, d);
    m.tri(a, b, c); m.tri(a, c, d); if (mir) { m.tri(a + half, c + half, b + half); m.tri(a + half, d + half, c + half); } };
  for (int z = 1; z + 1 < nz; z++) for (int y = 1; y + 1 < ny; y++) for (int x = mir ? 1 : 1; x + 1 < nx; x++) {
    bool s = G[id(x, y, z)] < 0;
    if (s != (G[id(x + 1, y, z)] < 0)) face(vi[id(x, y - 1, z - 1)], vi[id(x, y, z - 1)], vi[id(x, y, z)], vi[id(x, y - 1, z)], !s);
    if (s != (G[id(x, y + 1, z)] < 0)) face(vi[id(x - 1, y, z - 1)], vi[id(x - 1, y, z)], vi[id(x, y, z)], vi[id(x, y, z - 1)], !s);
    if (s != (G[id(x, y, z + 1)] < 0)) face(vi[id(x - 1, y - 1, z)], vi[id(x, y - 1, z)], vi[id(x, y, z)], vi[id(x - 1, y, z)], !s);
  }
  return m;
}
// A street tree in autumn, 7.5 m tall.
// A tuft of grass one unit high: kind 0 short and dense, 1 tall and leaning. uv.y runs up a blade; fewer and wider blades for a tuft farther off.
Mesh makeTuft(int kind, int lod) {
  static constexpr int BLADES[2][3] = {{30, 15, 8}, {24, 13, 7}}, PARTS[3] = {3, 2, 1}; Mesh M; Rng R(uint64_t(7100 + kind)); const float root = kind ? .34f : 1.5f, wide = (kind ? .026f : .058f) * (lod == 0 ? 1 : lod == 1 ? 1.7f : 2.8f); const int parts = PARTS[lod];
  for (int b = 0; b < BLADES[kind][lod]; b++) { const float a = R.r(0, 2 * PI), d = root * sqrtf(R.f()), h = R.r(.55f, 1), out = a + R.r(-1, 1), bend = (kind ? .42f : .60f) * h * R.r(.35f, 1), w = wide * R.r(.7f, 1.2f); const f3 o = V3(cosf(a) * d, 0, sinf(a) * d), to = V3(cosf(out), 0, sinf(out)), side = V3(-to.z, 0, to.x); M.set(M_GRASS, uint32_t(kind), rgba(R.f(), R.f(), 0)); uint32_t last = 0;
    for (int k = 0; k <= parts; k++) { const float u = float(k) / float(parts), taper = w * (1 - u * u * .85f); const f3 p = o + to * (bend * u * u) + V3(0, h * u * (1 - .18f * u * bend), 0), n = norm(V3(0, 1, 0) * (.35f + bend * u) - to * .6f); if (k == parts) { const uint32_t t = M.vert(p, n, V2(.5f, 1)); M.tri(last, last + 1, t); break; } const uint32_t q = M.vert(p - side * taper, n, V2(0, u)); M.vert(p + side * taper, n, V2(1, u)); if (k) { M.tri(last, last + 1, q); M.tri(last + 1, q + 1, q); } last = q; } }
  return M; }
Mesh makeGinkgo(int seed, int lod) {
  Mesh M; Rng R(uint64_t(900 + seed)); const float h = 7.5f; M.set(M_BARK, 0, rgba(.45f, .40f, .35f)); f3 top = V3(R.r(-.2f, .2f), h * .45f, R.r(-.2f, .2f)); M.cyl(V3(0, 0, 0), top, .17f, .11f, lod ? 5 : 9, false); std::vector<f3> tips;
  for (int k = 0; k < 9; k++) { float a = k * 2.4f + R.r(0, .5f), u = float(k) / 9; f3 s = top * (.62f + .38f * u), e = top + V3(cosf(a) * (1.7f - u), h * (.06f + .40f * u), sinf(a) * (1.7f - u)); M.cyl(s, e, .055f, .015f, lod ? 3 : 5, false); tips.push_back(e); tips.push_back(s + (e - s) * .65f); }
  tips.push_back(top + V3(0, h * .5f, 0)); int leaves = lod ? 420 : 1500; float big = lod ? 1.9f : 1;
  for (int k = 0; k < leaves; k++) { f3 c = tips[size_t(R.i(0, int(tips.size()) - 1))], o; do o = V3(R.r(-1, 1), R.r(-1, 1), R.r(-1, 1)); while (simd_dot(o, o) > 1); c += o * V3(.95f, .75f, .95f); f3 a = norm(V3(R.r(-1, 1), R.r(-.6f, .6f), R.r(-1, 1))), b = norm(simd_cross(a, V3(R.r(-1, 1), 1, R.r(-1, 1)))); float s = R.r(.07f, .14f) * big; f3 cc = V3(.72f, .42f, .03f) + (V3(.85f, .66f, .08f) - V3(.72f, .42f, .03f)) * R.f(); if (R.p(.2f)) cc = V3(.38f, .42f, .06f);
    M.set(M_LEAF, 0, rgba(V3(sqrtf(cc.x), sqrtf(cc.y), sqrtf(cc.z)))); f3 n = norm(o * .8f + V3(0, .4f, 0) + simd_cross(a, b) * .5f); uint32_t q = M.vert(c - a * s, n, V2(0, 0)); M.vert(c - b * s * .8f, n, V2(1, 0)); M.vert(c + a * s, n, V2(1, 1)); M.vert(c + b * s * .8f, n, V2(0, 1)); M.tri(q, q + 1, q + 2); M.tri(q, q + 2, q + 3); }
  return M; }
