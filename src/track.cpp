#include "track.h"
#include <algorithm>
#include <cstring>
// ---------------------------------------------------------------- one road
static std::vector<f3> catmull(const std::vector<f3>& cp, bool loop) {
  std::vector<f3> d; int n = int(cp.size()); auto P = [&](int i) { return loop ? cp[size_t((i + n) % n)] : i < 0 ? 2 * cp[0] - cp[1] : i >= n ? 2 * cp[size_t(n - 1)] - cp[size_t(n - 2)] : cp[size_t(i)]; };
  for (int i = 0; i < (loop ? n : n - 1); i++) { f3 a = P(i - 1), b = P(i), c = P(i + 1), e = P(i + 2);
    for (int k = 0; k < 40; k++) { float t = k / 40.f; d.push_back(0.5f * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t * t * t)); } }
  if (!loop) d.push_back(cp.back()); return d; }
static std::vector<f3> resample(const std::vector<f3>& d, float step, bool loop) {
  size_t n = d.size(), segs = loop ? n : n - 1; std::vector<float> L(segs + 1, 0); for (size_t i = 0; i < segs; i++) L[i + 1] = L[i] + simd_length(d[(i + 1) % n] - d[i]);
  float len = L.back(); int m = std::max(2, int(len / step)); std::vector<f3> o; size_t j = 0; int cnt = loop ? m : m + 1;
  for (int i = 0; i < cnt; i++) { float s = std::min(len * i / m, len - 1e-3f); while (j + 1 < segs && L[j + 1] < s) j++; float t = (s - L[j]) / std::max(1e-5f, L[j + 1] - L[j]); o.push_back(d[j] + (d[(j + 1) % n] - d[j]) * t); }
  if (!loop) o.back() = d.back(); return o; }
void Track::build(const std::vector<f3>& cp, bool loop, float halfWidth, int smooth) {
  closed = loop; auto d = resample(catmull(cp, loop), 2, loop);
  for (int it = 0; it < smooth; it++) { auto o = d; int m = int(d.size()); for (int i = loop ? 0 : 1; i < (loop ? m : m - 1); i++) d[size_t(i)] = o[size_t(i)] * 0.5f + (o[size_t((i + 1) % m)] + o[size_t((i + m - 1) % m)]) * 0.25f; }
  d = resample(d, 2, loop); a.assign(d.size(), {}); for (size_t i = 0; i < d.size(); i++) { a[i].p = d[i]; a[i].hw = halfWidth; }
  finish(); }
void Track::finish() {
  int m = int(a.size()); float s = 0;
  for (int i = 0; i < m; i++) { auto& q = a[size_t(i)]; q.t = norm(at(i + 1).p - at(i - 1).p); q.r = norm(simd_cross(q.t, V3(0, 1, 0))); if (q.tilt != 0) q.r = norm(q.r + V3(0, q.tilt, 0)); q.s = s; if (i + 1 < m || closed) s += simd_length(at(i + 1).p - q.p); }
  length = s; for (int i = 0; i < m; i++) { const auto &A = at(i - 1), &B = at(i + 1); float d = std::max(simd_distance(A.p, at(i).p) + simd_distance(at(i).p, B.p), .1f); f3 u = norm(at(i).p - A.p), v = norm(B.p - at(i).p); a[size_t(i)].k = !closed && (i == 0 || i == m - 1) ? 0 : (u.x * v.z - u.z * v.x) * 2 / d; }
  std::vector<float> k; for (auto& q : a) k.push_back(q.k); for (int it = 0; it < 2; it++) { auto o = k; for (int i = 0; i < m; i++) k[size_t(i)] = o[size_t(i)] * .5f + (o[size_t(wrap(i - 1))] + o[size_t(wrap(i + 1))]) * .25f; } for (int i = 0; i < m; i++) a[size_t(i)].k = k[size_t(i)]; }
Track::Hit Track::nearest(float x, float z, int hint, int window) const {
  int best = -1; float bd = 1e18f; auto test = [&](int i) { float dx = x - a[size_t(i)].p.x, dz = z - a[size_t(i)].p.z, q = dx * dx + dz * dz; if (q < bd) { bd = q; best = i; } };
  if (hint >= 0) { for (int k = -window; k <= window; k++) test(wrap(hint + k)); if (window == 14 && bd > 900) best = -1; }
  if (best < 0) { bd = 1e18f; for (int i = 0; i < int(a.size()); i += 4) test(i); int b = best; for (int k = -4; k <= 4; k++) test(wrap(b + k)); }
  float along = (x - a[size_t(best)].p.x) * a[size_t(best)].t.x + (z - a[size_t(best)].p.z) * a[size_t(best)].t.z; if (along < 0) best = wrap(best - 1); if (!closed) best = std::min(best, int(a.size()) - 2);
  const auto &A = a[size_t(best)], &B = at(best + 1); f3 e = B.p - A.p; float t = clampf(((x - A.p.x) * e.x + (z - A.p.z) * e.z) / (e.x * e.x + e.z * e.z), 0, 1);
  Hit h; h.i = best; h.p = A.p + e * t; h.t = norm(A.t + (B.t - A.t) * t); h.r = norm(A.r + (B.r - A.r) * t); h.s = A.s + t * simd_length(e);
  h.d = (x - h.p.x) * h.r.x + (z - h.p.z) * h.r.z; h.hw = lerpf(A.hw, B.hw, t); h.elevated = A.elevated; h.tunnel = A.tunnel; h.walk = lerpf(A.walk, B.walk, t); return h; }
Track::Hit Track::sample(float s) const {
  s = closed ? fmodf(fmodf(s, length) + length, length) : clampf(s, 0, length - .01f); int n = int(a.size()), i = std::clamp(int(std::upper_bound(a.begin(), a.end(), s, [](float v, const TrackSample& q) { return v < q.s; }) - a.begin()) - 1, 0, segments() - 1); (void)n;
  const auto &A = a[size_t(i)], &B = at(i + 1); float L = std::max(1e-4f, simd_length(B.p - A.p)), t = (s - A.s) / L;
  Hit h; h.i = i; h.s = s; h.p = A.p + (B.p - A.p) * t; h.t = norm(A.t + (B.t - A.t) * t); h.r = norm(A.r + (B.r - A.r) * t); h.hw = lerpf(A.hw, B.hw, t); h.elevated = A.elevated; h.tunnel = A.tunnel; h.walk = lerpf(A.walk, B.walk, t); return h; }
bool Track::nearGap(float s, float m, int side) const { for (auto& g : gaps) { if (side && g.side && side != g.side) continue; float d = fabsf(s - g.s); if (closed) d = std::min(d, length - d); if (d < g.half + m) return true; } return false; }

// ---------------------------------------------------------------- land
float Terrain::at(float x, float z, f3* n) const {
  if (h.empty()) { if (n) *n = V3(0, 1, 0); return 0; } // a track without land around it, as in the tests
  float u = clampf((x - LAND_X0) / C, 0, W - 1.001f), w = clampf((z - LAND_Z0) / C, 0, H - 1.001f); int i = int(u), j = int(w); float fx = u - i, fz = w - j, a = v(i, j), b = v(i + 1, j), c = v(i, j + 1), d = v(i + 1, j + 1), gx, gz, y;
  if (fx + fz < 1) { gx = b - a; gz = c - a; y = a + gx * fx + gz * fz; } else { gx = d - c; gz = d - b; y = d - gx * (1 - fx) - gz * (1 - fz); }
  if (n) *n = norm(V3(-gx / C, 1, -gz / C)); return y; }

float Terrain::roadEdge(float x, float z) const { float u = clampf((x - LAND_X0) / C, 0, W - 1.001f), w = clampf((z - LAND_Z0) / C, 0, H - 1.001f); int i = int(u), j = int(w); float fx = u - i, fz = w - j; auto e = [&](int a, int b) { return edge[size_t(b) * W + size_t(a)]; }; return lerpf(lerpf(e(i, j), e(i + 1, j), fx), lerpf(e(i, j + 1), e(i + 1, j + 1), fx), fz); }

// ---------------------------------------------------------------- the network
namespace {
struct In { const char *p, *e; bool ok = true; template <class T> T get() { T v{}; if (e - p < std::ptrdiff_t(sizeof(T))) { ok = false; return v; } memcpy(&v, p, sizeof(T)); p += sizeof(T); return v; } const char* take(size_t n) { if (size_t(e - p) < n) { ok = false; return nullptr; } auto q = p; p += n; return q; } };
struct FilePoint { float x, y, z; uint8_t flags, zone; uint16_t pad; };
}
// Adds points where a road bends and leaves out those that change nothing, so bends are round and straight streets are cheap.
static std::vector<TrackSample> refine(const std::vector<FilePoint>& in, bool loop, float hw, float most) {
  int n = int(in.size()); auto P = [&](int i) { i = loop ? ((i % n) + n) % n : std::clamp(i, 0, n - 1); return V3(in[size_t(i)].x, in[size_t(i)].y, in[size_t(i)].z); }; std::vector<TrackSample> d; std::vector<bool> must;
  for (int i = 0; i < (loop ? n : n - 1); i++) { f3 a = P(i - 1), b = P(i), c = P(i + 1), e = P(i + 2); if (!loop && i == 0) a = 2 * b - c; if (!loop && i == n - 2) e = 2 * c - b; auto& f = in[size_t(i)]; const bool turn = f.flags != in[size_t((i + 1) % n)].flags;
    for (int k = 0; k < 4; k++) { float t = k / 4.f; TrackSample q{}; q.p = 0.5f * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t * t * t); q.hw = hw; q.elevated = f.flags & 1; q.tunnel = f.flags & 2; q.zone = f.zone; d.push_back(q); must.push_back(k == 0 && (turn || f.flags != in[size_t((i + n - 1) % n)].flags)); } }
  if (!loop) { TrackSample q{}; auto& f = in.back(); q.p = P(n - 1); q.hw = hw; q.elevated = f.flags & 1; q.tunnel = f.flags & 2; q.zone = f.zone; d.push_back(q); must.push_back(true); }
  if (!loop && hw < 6) { int m = int(d.size()); for (int i = 0; i < m; i++) { int e = std::min(i, m - 1 - i); if (e <= 8 || (e <= 16 && e % 2 == 0)) must[size_t(i)] = true; } } // road ends open out or end in a turning circle
  int m = int(d.size()); std::vector<TrackSample> o; o.push_back(d[0]); int last = 0;
  while (last < m - 1) { int j = last + 1; for (int t = last + 2; t < m; t++) { f3 A = d[size_t(last)].p, e = d[size_t(t)].p - A; float L = simd_length(e); if (L > most || must[size_t(t - 1)]) break; bool fine = true; for (int q = last + 1; q < t && fine; q++) { f3 v = d[size_t(q)].p - A; fine = simd_length(v - e * (simd_dot(v, e) / (L * L))) < .012f; } if (!fine) break; j = t; } o.push_back(d[size_t(j)]); last = j; }
  if (loop && simd_distance(o.back().p, o.front().p) < .6f) o.pop_back(); return o; }
int Net::find(const char* name, int part) const { for (size_t i = 0; i < r.size(); i++) if (r[i].name == name && part-- == 0) return int(i); return -1; }
bool Net::load(const std::string& file) {
  std::vector<char> data; { FILE* f = fopen(file.c_str(), "rb"); if (!f) { fprintf(stderr, "no map at %s\n", file.c_str()); return false; } fseek(f, 0, SEEK_END); data.resize(size_t(ftell(f))); rewind(f); size_t got = fread(data.data(), 1, data.size(), f); fclose(f); if (got != data.size()) return false; }
  In in{data.data(), data.data() + data.size()}; const char* magic = in.take(4); uint32_t w = in.get<uint32_t>(), count = in.get<uint32_t>(); float cell = in.get<float>(), half = in.get<float>();
  if (!magic || memcmp(magic, "NSM2", 4) || w != uint32_t(Terrain::W) || cell != Terrain::C || half != LAND_X1 || count > 60000) { fprintf(stderr, "%s was written for another version of the game\n", file.c_str()); return false; }
  size_t cells = size_t(w) * w; ter.h.resize(cells); ter.edge.resize(cells); if (auto q = in.take(cells * 2)) for (size_t i = 0; i < cells; i++) { uint16_t v; memcpy(&v, q + i * 2, 2); ter.h[i] = v / 128.f - 20; } if (auto q = in.take(cells)) for (size_t i = 0; i < cells; i++) ter.edge[i] = uint8_t(q[i]) / 3.f - 5;
  if (in.get<uint32_t>() != uint32_t(Terrain::ZW)) return false; if (auto q = in.take(size_t(Terrain::ZW) * Terrain::ZW)) ter.zone.assign(q, q + Terrain::ZW * Terrain::ZW);
  r.clear(); r.reserve(count + 8);
  for (uint32_t k = 0; k < count && in.ok; k++) { r.emplace_back(); Track& t = r.back(); t.kind = RoadKind(std::min<uint8_t>(in.get<uint8_t>(), RIVER)); t.closed = in.get<uint8_t>(); t.oneway = in.get<uint8_t>(); uint8_t nl = in.get<uint8_t>(); float hw = in.get<float>(); t.twin = in.get<int32_t>(); if (auto q = in.take(nl)) t.name.assign(q, nl); if (t.name.empty()) t.name = "Side Street";
    uint32_t n = in.get<uint32_t>(); if (n < 2 || n > 100000) return false; std::vector<FilePoint> p(n); if (auto q = in.take(n * sizeof(FilePoint))) memcpy(p.data(), q, n * sizeof(FilePoint)); t.a = refine(p, t.closed, hw, t.fast() || t.kind == RAIL ? 12 : 10); t.finish();
    uint32_t g = in.get<uint32_t>(); for (uint32_t i = 0; i < g && in.ok; i++) { Gap v; v.s = in.get<float>(); v.half = in.get<float>(); v.side = in.get<int32_t>(); t.gaps.push_back(v); } for (auto& e : t.end) { e.type = in.get<int32_t>(); e.host = in.get<int32_t>(); e.s = in.get<float>(); } }
  uint32_t nc = in.get<uint32_t>(); for (uint32_t i = 0; i < nc && in.ok; i++) { in.get<int32_t>(); in.get<int32_t>(); f3 p; p.x = in.get<float>(); p.y = in.get<float>(); p.z = in.get<float>(); in.get<float>(); crossings.push_back(p); } if (!in.ok) { fprintf(stderr, "%s is damaged\n", file.c_str()); return false; }
  for (auto& t : r) for (auto& e : t.end) if (e.host >= int(r.size())) e.host = -1;
  { std::vector<std::vector<float>> flat(r.size()); auto real = [&](int k, float s) { auto& t = r[size_t(k)]; auto& c = flat[size_t(k)]; if (c.empty()) for (int i = 0; i <= t.segments(); i++) c.push_back(i ? c.back() + hypotf(t.at(i).p.x - t.at(i - 1).p.x, t.at(i).p.z - t.at(i - 1).p.z) : 0); int i = std::clamp(int(std::upper_bound(c.begin(), c.end(), s) - c.begin()) - 1, 0, t.segments() - 1); float a = t.at(i).s, b = i + 1 < int(t.a.size()) ? t.a[size_t(i + 1)].s : t.length; return a + (b - a) * clampf((s - c[size_t(i)]) / std::max(c[size_t(i + 1)] - c[size_t(i)], .01f), 0, 1); }; // the file measures along the plan, the game along the slope
    for (int k = 0; k < int(r.size()); k++) { for (auto& g : r[size_t(k)].gaps) g.s = real(k, g.s); for (auto& e : r[size_t(k)].end) if (e.host >= 0) e.s = real(e.host, e.s); } }
  for (auto& t : r) if (!t.closed) for (int q = 0; q < 2; q++) if (t.end[q].host >= 0 && t.end[q].type == RoadEnd::TEE) { auto h = r[size_t(t.end[q].host)].nearest((q ? t.a.back() : t.a.front()).p.x, (q ? t.a.back() : t.a.front()).p.z); if (fabsf(h.d) < h.hw + .3f && hypotf((q ? t.a.back() : t.a.front()).p.x - h.p.x, (q ? t.a.back() : t.a.front()).p.z - h.p.z) < h.hw + .3f) continue; TrackSample x = q ? t.a.back() : t.a.front(); x.p = h.p; if (q) t.a.push_back(x); else t.a.insert(t.a.begin(), x); t.finish(); } // an end that stops short is led onto its road
  // Mouths of side streets widen; slip roads lie on the carriageway they run into.
  for (auto& t : r) if (!t.closed) for (int q = 0; q < 2; q++) if (f3 p = q ? t.a.back().p : t.a.front().p; onPad(p.x, p.z) && t.end[q].type >= RoadEnd::DEAD) t.end[q].type = RoadEnd::OPEN;
  for (auto& t : r) if (!t.closed) for (int q = 0; q < 2; q++) if (t.end[q].type == RoadEnd::LEAD && t.end[q].host >= 0) { // a motorway that ends in a ramp narrows down to it, so no wall stands beside the opening
    Track& H = r[size_t(t.end[q].host)]; const float at = t.end[q].s < H.length * .5f ? 0 : H.length, w = (q ? t.a.back() : t.a.front()).hw; for (auto& s : H.a) if (float d = fabsf(s.s - at); d < 90) s.hw = std::min(s.hw, w + (s.hw - w) * d / 90); }
  for (auto& t : r) { if (t.closed) continue; const float R = 6.5f; for (auto& s : t.a) for (int q = 0; q < 2; q++) { float d = q ? t.length - s.s : s.s; if (t.end[q].type == RoadEnd::DEAD && d < 13.6f) s.hw = std::max(d < 6.8f ? 1.2f : s.hw, sqrtf(std::max(0.f, 46.2f - (6.8f - d) * (6.8f - d)))); if (t.end[q].host < 0) continue; const Track& H = r[size_t(t.end[q].host)];
        if (t.end[q].type == RoadEnd::TEE) { if (d < R) s.hw += R - sqrtf(std::max(0.f, R * R - (R - d) * (R - d))); }
        if (t.end[q].type == RoadEnd::MERGE && d >= 130) { auto h = H.nearest(s.p.x, s.p.z); if (fabsf(h.p.y - s.p.y) < 2) s.p.y = lerpf(s.p.y, h.p.y - .03f, smooth01(h.hw + s.hw + 6, h.hw + 1.2f, hypotf(s.p.x - h.p.x, s.p.z - h.p.z))); }
        if (t.end[q].type == RoadEnd::MERGE && d < 130) { auto h = H.nearest(s.p.x, s.p.z); if (fabsf(h.d) < h.hw + s.hw + .5f && fabsf(h.p.y - s.p.y) < 2) s.p.y = h.p.y - .03f * smooth01(h.hw + s.hw + .5f, h.hw + s.hw - 1.5f, fabsf(h.d)); } }
    t.finish(); }
  // Where a street meets another it lies in the surface of the road it joins, however that one slopes, and twists back to level behind the mouth.
  for (int pass = 0; pass < 2; pass++) for (auto& t : r) if (!t.closed) { struct Mouth { float d = 0, y = 0, tilt = 0; } m[2]; struct Lie { int i; float y, tilt; }; std::vector<Lie> lies; const int n = int(t.a.size());
    for (int q = 0; q < 2; q++) if (t.end[q].type == RoadEnd::TEE && t.end[q].host >= 0) { const Track& first = r[size_t(t.end[q].host)]; for (int k = 0; k < n; k++) { const int i = q ? n - 1 - k : k; const auto& s = t.a[size_t(i)]; const float d = q ? t.length - s.s : s.s; const Track* on = &first; auto h = first.nearest(s.p.x, s.p.z); float away = hypotf(s.p.x - h.p.x, s.p.z - h.p.z);
          for (auto& e : first.end) if (!first.closed && e.type == RoadEnd::TEE && e.host >= 0 && &r[size_t(e.host)] != &t) { auto g = r[size_t(e.host)].nearest(s.p.x, s.p.z); float w = hypotf(s.p.x - g.p.x, s.p.z - g.p.z); if (w < g.hw + 3 && w - g.hw < away - h.hw) on = &r[size_t(e.host)], h = g, away = w; } // three roads in one place
          if (k && (d > 45 || away > h.hw + (on->kind == RING ? .5f : 3))) break; // still on the other road's asphalt
          const float flat = std::max(hypotf(h.t.x, h.t.z), .1f), tilt = (s.r.x * h.t.x + s.r.z * h.t.z) * h.t.y / (flat * flat) + (s.r.x * h.r.x + s.r.z * h.r.z) * h.r.y, y = h.p.y + h.r.y * h.d - .015f; m[q] = {d, y - s.p.y, tilt}; lies.push_back({i, y, tilt}); } }
    if (lies.empty()) continue; float room[2] = {1e9f, 1e9f}; for (int q = 0; q < 2; q++) if (t.end[!q].type == RoadEnd::MERGE && t.end[!q].host >= 0) for (auto& s : t.a) { const float d = q ? t.length - s.s : s.s; auto h = r[size_t(t.end[!q].host)].nearest(s.p.x, s.p.z); if (d > m[q].d && hypotf(s.p.x - h.p.x, s.p.z - h.p.z) < h.hw + s.hw + .5f && fabsf(h.p.y - s.p.y) < 2) room[q] = std::min(room[q], std::max(d - m[q].d, 10.f)); } // what lies on a motorway stays there
    for (auto& s : t.a) for (int q = 0; q < 2; q++) { const float d = (q ? t.length - s.s : s.s) - m[q].d; s.p.y += m[q].y * smooth01(std::min(room[q], std::max(t.kind == RAMP ? 30.f : 16.f, fabsf(m[q].y) * (t.kind == RAMP ? 60 : 24))), 0, d); s.tilt += m[q].tilt * smooth01(std::min(room[q], 14.f), 0, d); } for (auto& l : lies) { t.a[size_t(l.i)].p.y = l.y; t.a[size_t(l.i)].tilt = l.tilt; } t.finish(); }
  // The land is a 4 m grid: press it under every road bed, and turn a stretch that hangs free next to a bridge into part of the bridge.
  { std::vector<uint8_t> bed(ter.h.size(), 0); constexpr float C = Terrain::C; constexpr int W = Terrain::W;
    for (int pass = 0; pass < 2; pass++) for (auto& t : r) if (t.kind != RIVER) for (float s = 0; s < t.length; s += 2) { auto q = t.sample(s); if (pass != int(q.elevated && !q.tunnel)) continue; if (q.tunnel && t.sample(std::max(0.f, s - 7)).tunnel && t.sample(std::min(t.length, s + 7)).tunnel) continue; float R = q.hw + (pass ? 3.6f : 4.6f); // one grid step beyond the edge, so that no triangle leans in
        int x0 = std::max(0, int((q.p.x - R - LAND_X0) / C)), x1 = std::min(W - 1, int((q.p.x + R - LAND_X0) / C) + 1), z0 = std::max(0, int((q.p.z - R - LAND_Z0) / C)), z1 = std::min(W - 1, int((q.p.z + R - LAND_Z0) / C) + 1);
        for (int z = z0; z <= z1; z++) for (int x = x0; x <= x1; x++) { f3 d = V3(LAND_X0 + x * C, 0, LAND_Z0 + z * C) - q.p; float al = d.x * q.t.x + d.z * q.t.z, la = d.x * q.r.x + d.z * q.r.z; if (fabsf(al) > 2.4f || fabsf(la) > R) continue; size_t k = size_t(z) * W + size_t(x); float y = q.p.y + q.t.y * al + q.r.y * la - (pass && !bed[k] ? 1.75f : .2f); if (!pass) bed[k] = 1; ter.h[k] = std::min(ter.h[k], y); } }
    for (auto& t : r) if (t.kind != RIVER) for (int i = 0; i < t.segments(); i++) { auto& q = t.a[size_t(i)]; if (q.elevated || q.tunnel) continue; float gap = 0; f3 e = t.at(i + 1).p - q.p; for (float u : {0.f, .33f, .67f, 1.f}) for (float d : {-.9f, 0.f, .9f}) { f3 p = q.p + e * u + q.r * (q.hw * d); gap = std::max(gap, p.y - ter.at(p.x, p.z)); } if (gap > .9f) q.elevated = true; } }
  // Pavements in town, and barriers wherever leaving the road would end badly.
  for (auto& t : r) { int m = int(t.a.size()); if (t.kind >= RAIL) continue;
    std::vector<float> w; for (auto& q : t.a) w.push_back(t.street() && !q.elevated && !q.tunnel && (q.zone == B_CITY || q.zone == B_MODERN) ? (t.kind == SMALL ? 1.7f : 3.4f) : 0); for (int it = 0; it < 6; it++) { auto o = w; for (int i = 0; i < m; i++) w[size_t(i)] = (o[size_t(t.wrap(i - 1))] + 2 * o[size_t(i)] + o[size_t(t.wrap(i + 1))]) / 4; } for (int i = 0; i < m; i++) t.a[size_t(i)].walk = w[size_t(i)] < .4f ? 0 : w[size_t(i)];
    for (int k = 0; k < 2; k++) { std::vector<uint8_t> f(size_t(m), 0), g(size_t(m), 0);
      for (int i = 0; i < m; i++) { auto& q = t.a[size_t(i)]; float drop = 0, wet = 0; for (float o : {3.f, 6.f, 10.f, 15.f}) { f3 p = q.p + q.r * ((k ? 1 : -1) * (q.hw + o)); float y = ter.at(p.x, p.z); drop = std::max(drop, q.p.y - y - o * .28f); bool lake = ter.biome(p.x, p.z) == B_LAKE; if (y < WATER_Y || (lake && y < LAKE_Y)) wet = 1; } bool outer = (k ? -q.k : q.k) > .014f, town = q.walk > 0;
        f[size_t(i)] = q.elevated || q.tunnel || t.fast() || (t.kind == RAMP) || drop > 1.6f || wet > 0 || (outer && !town && q.zone >= B_NATURE); g[size_t(i)] = q.elevated || q.tunnel || drop > 4.5f || wet > 0; }
      auto runs = [&](std::vector<uint8_t>& v, float fill, float keep) { for (int pass = 0; pass < 2; pass++) { uint8_t want = uint8_t(pass); float lim = pass ? keep : fill; for (int i = 0; i < m;) { int j = i; while (j < m && v[size_t(j)] == v[size_t(i)]) j++; float len = t.a[size_t(std::min(j, m - 1))].s - t.a[size_t(i)].s; if (v[size_t(i)] == want && len < lim && i > 0 && j < m) for (int q = i; q < j; q++) v[size_t(q)] = !want; i = j; } } }; runs(f, 26, 14); runs(g, 20, 0);
      for (int i = 0; i < m; i++) { t.a[size_t(i)].rail[k] = f[size_t(i)] || g[size_t(i)]; t.a[size_t(i)].guard[k] = g[size_t(i)]; } } }
  // Draw the land finely where it bends and coarsely where it is even, and make the height field match what is drawn so cars never float.
  constexpr int W = Terrain::W, T = Terrain::TILE, TW = (W - 1) / T; ter.step.assign(size_t(TW) * TW, 1); auto& G = ter;
  for (auto& t : r) if (t.drivable()) for (auto& s : t.a) if (!s.elevated && !s.tunnel) for (float d : {-.9f, 0.f, .9f}) { // joints move a road's edge by a few centimetres: no grass through the asphalt
    f3 p = s.p + s.r * (s.hw * d); float over = G.at(p.x, p.z) - p.y + .02f; if (over <= 0 || over > .5f) continue; int X = std::clamp(int((p.x - LAND_X0) / Terrain::C), 0, W - 2), Z = std::clamp(int((p.z - LAND_Z0) / Terrain::C), 0, W - 2); for (int k = 0; k < 4; k++) G.v(X + (k & 1), Z + (k >> 1)) -= over; }
  for (int tz = 0; tz < TW; tz++) for (int tx = 0; tx < TW; tx++) { float e = 80, mx = -99; for (int j = 0; j <= T; j++) for (int i = 0; i <= T; i++) { e = std::min(e, G.edge[size_t(tz * T + j) * W + size_t(tx * T + i)]); mx = std::max(mx, G.v(tx * T + i, tz * T + j)); } uint8_t& st = G.step[size_t(tz * TW + tx)]; if (mx < WATER_Y - 6) { st = 0; continue; }
      const float allow = e < 12 ? .05f : e < 60 ? .16f : .55f; for (int s : {2, 4, 8}) { float worst = 0; for (int cz = 0; cz < T && worst <= allow; cz += s) for (int cx = 0; cx < T; cx += s) { int X = tx * T + cx, Z = tz * T + cz; float A = G.v(X, Z), B = G.v(X + s, Z), C = G.v(X, Z + s), D = G.v(X + s, Z + s); for (int j = 0; j <= s; j++) for (int i = 0; i <= s; i++) { float u = float(i) / s, v = float(j) / s, y = u + v < 1 ? A + (B - A) * u + (C - A) * v : D + (C - D) * (1 - u) + (B - D) * (1 - v); worst = std::max(worst, fabsf(G.v(X + i, Z + j) - y)); } } if (worst > allow) break; st = uint8_t(s); } }
  for (int s : {2, 4, 8}) for (int tz = 0; tz < TW; tz++) for (int tx = 0; tx < TW; tx++) if (G.step[size_t(tz * TW + tx)] == s) for (int cz = 0; cz < T; cz += s) for (int cx = 0; cx < T; cx += s) { int X = tx * T + cx, Z = tz * T + cz; float A = G.v(X, Z), B = G.v(X + s, Z), C = G.v(X, Z + s), D = G.v(X + s, Z + s); for (int j = 0; j <= s; j++) for (int i = 0; i <= s; i++) { float u = float(i) / s, v = float(j) / s; G.v(X + i, Z + j) = u + v < 1 ? A + (B - A) * u + (C - A) * v : D + (C - D) * (1 - u) + (B - D) * (1 - v); } }
  index(); return true; }
void Net::index() {
  struct Item { uint32_t cell; float d; Ref ref; }; std::vector<Item> v; std::vector<std::pair<uint32_t, Ref>> f;
  for (size_t q = 0; q < r.size(); q++) { auto& t = r[q]; auto& a = t.a; size_t first = v.size();
    for (int i = 0; i < int(a.size()); i++) { const auto& A = a[size_t(i)]; { int x = int((A.p.x - LAND_X0) / FC), z = int((A.p.z - LAND_Z0) / FC); if (x >= 0 && z >= 0 && x < FW && z < FW) f.push_back({uint32_t(z * FW + x), {uint16_t(q), uint16_t(i)}}); } if (t.kind == RIVER) continue;
      const auto& B = t.at(i + 1); float L = i + 1 < int(a.size()) || t.closed ? simd_length(B.p - A.p) : 0; int parts = std::max(1, int(ceilf(L / 5)));
      for (int k = 0; k < parts; k++) { f3 p = A.p + (B.p - A.p) * (float(k) / parts); float R = A.hw + t.side(A) + 2 + GC * .75f + 1; int cx = int((p.x - LAND_X0) / GC), cz = int((p.z - LAND_Z0) / GC), n = int(R / GC) + 1;
        for (int z = std::max(0, cz - n); z <= std::min(GH - 1, cz + n); z++) for (int x = std::max(0, cx - n); x <= std::min(GW - 1, cx + n); x++) { float d = hypotf(LAND_X0 + (x + .5f) * GC - p.x, LAND_Z0 + (z + .5f) * GC - p.z); if (d < R) v.push_back({uint32_t(z * GW + x), d, {uint16_t(q), uint16_t(i)}}); } } }
    std::sort(v.begin() + std::ptrdiff_t(first), v.end(), [](const Item& x, const Item& y) { return x.cell != y.cell ? x.cell < y.cell : x.d < y.d; }); size_t o = first; for (size_t i = first; i < v.size(); i++) { bool old = false; for (size_t k = o; k-- > first && v[k].cell == v[i].cell && !old;) { float ds = fabsf(a[v[k].ref.i].s - a[v[i].ref.i].s); old = std::min(ds, t.closed ? t.length - ds : ds) < 60; } if (!old) v[o++] = v[i]; } v.resize(o); } // one entry per road and cell, its nearest sample; two where a ramp crosses itself
  start.assign(size_t(GW) * GH + 1, 0); for (auto& i : v) start[i.cell + 1]++; for (size_t i = 1; i < start.size(); i++) start[i] += start[i - 1]; refs.resize(v.size()); { auto at = start; for (auto& i : v) refs[at[i.cell]++] = i.ref; }
  far.assign(size_t(FW) * FW + 1, 0); for (auto& i : f) far[i.first + 1]++; for (size_t i = 1; i < far.size(); i++) far[i] += far[i - 1]; farRefs.resize(f.size()); { auto at = far; for (auto& i : f) farRefs[at[i.first]++] = i.second; } }
int Net::covers(float x, float z, float y, int self, float m) const { // the road whose asphalt lies here at height y
  int cx = int((x - LAND_X0) / GC), cz = int((z - LAND_Z0) / GC); if (cx < 0 || cz < 0 || cx >= GW || cz >= GH) return -1; uint32_t c = uint32_t(cz * GW + cx);
  for (uint32_t k = start[c]; k < start[c + 1]; k++) { if (int(refs[k].road) == self) continue; auto& t = r[refs[k].road]; if (t.kind >= RAIL) continue; auto h = t.nearest(x, z, refs[k].i, 2); if (!t.closed && (h.s <= 0 || h.s >= t.length) && fabsf(simd_dot(V3(x, h.p.y, z) - h.p, h.t)) > .3f + m) continue; if (hypotf(x - h.p.x, z - h.p.z) < h.hw + m && fabsf(h.p.y - y) < 2) return refs[k].road; } return -1; }
float Net::ground(float x, float z, float y, f3* n, bool* onRoad, int* road) const {
  if (onRoad) *onRoad = false; int cx = int(floorf((x - LAND_X0) / GC)), cz = int(floorf((z - LAND_Z0) / GC)); float bestY = -1e9f; int bestRank = 0; f3 bn = V3(0, 1, 0); int br = -1;
  if (cx >= 0 && cz >= 0 && cx < GW && cz < GH) for (uint32_t k = start[size_t(cz * GW + cx)]; k < start[size_t(cz * GW + cx) + 1]; k++) { const Track& t = r[refs[k].road]; auto h = t.nearest(x, z, refs[k].i, 7); float ad = fabsf(h.d);
      if (!t.closed) { const auto& A = t.a.front(); const auto& B = t.a.back(); if ((h.i == 0 && simd_dot(V3(x, A.p.y, z) - A.p, A.t) < -.3f) || (h.i >= t.segments() - 1 && simd_dot(V3(x, B.p.y, z) - B.p, B.t) > .3f)) continue; }
      const auto& q0 = t.at(h.i); const float walk = lerpf(q0.walk, t.at(h.i + 1).walk, .5f); if (t.kind == RAIL && !h.elevated && ad > 2.2f) continue; float edge = h.hw + (h.elevated ? .6f : std::max(t.shoulder(), walk)); if (ad > edge + .3f || y < h.p.y - 1.6f || (h.tunnel && y > h.p.y + 7)) continue; if (h.elevated && y > h.p.y + 30) continue;
      int rank = ad < h.hw ? 2 : 1; const float lie = h.p.y + h.r.y * h.d; float hy = lie; if (rank == 1 && !h.elevated) hy = walk > 0 ? lie + (t.nearGap(h.s, 0, h.d > 0 ? 1 : -1) ? -.02f : Track::CURB * smooth01(h.hw, h.hw + .22f, ad)) : lie - .30f * smooth01(h.hw + .2f, edge + .3f, ad);
      if (t.kind == RAIL) rank = 1, hy = lie; // at a level crossing the road's own surface counts
      if (rank > bestRank || (rank == bestRank && hy > bestY)) { bestRank = rank; bestY = hy; bn = norm(simd_cross(h.r, h.t)); br = refs[k].road; } }
  if (bestRank == 2 || (bestRank == 1 && bestY > -1e8f)) { if (n) *n = bn; if (onRoad) *onRoad = bestRank == 2; if (road) *road = br; return bestY; }
  if (road) *road = -1; float g = ter.at(x, z, n); for (auto& p : paved) { f2 d = V2(x, z) - p.c; if (fabsf(simd_dot(d, p.ax)) > p.h.x || fabsf(simd_dot(d, V2(-p.ax.y, p.ax.x))) > p.h.y || p.y < g - .4f || y < p.y - 1.6f) continue; if (n) *n = V3(0, 1, 0); if (onRoad) *onRoad = true; return p.y; } return g; }
Net::Near Net::nearest(float x, float z, float y, bool rails) const {
  Near b; int cx = std::clamp(int((x - LAND_X0) / FC), 0, FW - 1), cz = std::clamp(int((z - LAND_Z0) / FC), 0, FW - 1); int last = -1; std::vector<std::pair<uint16_t, uint16_t>> seen;
  for (int ring = 0; ring < FW; ring++) { if (last >= 0 && ring > last) break; seen.clear();
    for (int j = cz - ring; j <= cz + ring; j++) for (int i = cx - ring; i <= cx + ring; i++) { if (std::max(abs(i - cx), abs(j - cz)) != ring || i < 0 || j < 0 || i >= FW || j >= FW) continue; uint32_t c = uint32_t(j * FW + i); int road = -1; float bd = 0; int bi = 0; auto flush = [&] { if (road < 0) return; auto& t = r[size_t(road)]; auto h = t.nearest(x, z, bi, 3); float d = std::max(0.f, hypotf(x - h.p.x, z - h.p.z) - h.hw) + (y > -1e8f ? fabsf(y - h.p.y) * .6f : 0); if (d < b.dist) { b.dist = d; b.road = road; b.h = h; } };
        for (uint32_t k = far[c]; k < far[c + 1]; k++) { auto& q = farRefs[k]; if (!rails && r[q.road].kind >= RAIL) continue; const f3& p = r[q.road].a[q.i].p; float d = (p.x - x) * (p.x - x) + (p.z - z) * (p.z - z); if (int(q.road) != road) { flush(); road = q.road; bd = 1e18f; } if (d < bd) { bd = d; bi = q.i; } } flush(); }
    if (last < 0 && b.road >= 0) last = std::min(FW, int(b.dist / FC) + 1 + ring / 4); }
  return b; }
