// What the renderer works out about the finished world before the first frame: how high the ground and the roads are, a coarse copy of the land
// for things far away, a fingerprint, and the file with baked light. No Metal in here.
#pragma once
#include "scene.h"
#include <atomic>
#include <cstring>
#include <memory>
#include <string>

#ifdef NS_PORTABLE
#include <algorithm>
#include <thread>
struct simd_half4 { _Float16 x, y, z, w; _Float16 operator[](int i) const { return (&x)[i]; } }; inline simd_half4 simd_half(f4 v) { return {_Float16(v.x), _Float16(v.y), _Float16(v.z), _Float16(v.w)}; }
template <class F> void parallel(size_t n, F f) { std::atomic<size_t> next{0}; std::vector<std::thread> t(std::clamp<size_t>(std::thread::hardware_concurrency(), 1, 16)); for (auto& k : t) k = std::thread([&] { for (size_t i; (i = next++) < n;) f(i); }); for (auto& k : t) k.join(); }
#else
#include <Foundation/Foundation.h>
template <class F> void parallel(size_t n, F f) { auto* p = &f; dispatch_apply(n, DISPATCH_APPLY_AUTO, ^(size_t i) { (*p)(i); }); }
#endif

// ---------------------------------------------------------------- heights
// Read off the world mesh itself, so it does not matter who built it. ground: the open land, water or street of a column; deck: a road well above or below it, or the ground once more.
struct Heights {
  static constexpr int SUB = 2, W = PROBE_X * SUB, H = PROBE_Z * SUB; static constexpr float CELL = PROBE_STEP / SUB, NONE = -1e9f, APART = 4; // measured on a grid twice as fine as the probe columns
  std::vector<float> ground, deck; std::vector<float> fine; std::vector<uint32_t> cover; // the last two on the fine grid: ground, and the triangle that forms it (~0: none)
  static int kind(uint32_t mat) { switch (mat & 255) { case M_TERRAIN: case M_GROUND: case M_WATER: case M_SAND: case M_SNOW: case M_ROCK: return 1; case M_ROAD: case M_SIDEWALK: case M_BALLAST: return 2; default: return 0; } } // 1 land, 2 road
  static uint16_t pack(float y) { return uint16_t(clampf((y - WORLD_LOW) / WORLD_RISE, 0, 1) * 65535 + .5f); }
  explicit Heights(const Scene& S) {
    const size_t N = size_t(W) * size_t(H); std::vector<float> land(N, NONE), low(N, -NONE), high(N, NONE); std::vector<uint32_t> road(N, ~0u); cover.assign(N, ~0u); const int BAND = 16; auto& M = S.mesh;
    parallel(size_t(H + BAND - 1) / BAND, [&](size_t band) { const int r0 = int(band) * BAND, r1 = std::min(H, r0 + BAND); const float z0 = WORLD_MIN_Z + float(r0) * CELL, z1 = WORLD_MIN_Z + float(r1) * CELL;
      for (auto& q : S.zones) if (q.hi.z >= z0 && q.lo.z <= z1) for (uint32_t c = q.cluster; c < q.cluster + q.clusters; c++) { auto& k = S.clusters[c]; if (k.hi.z < z0 || k.lo.z > z1) continue;
        for (uint32_t t = k.first; t < k.first + k.count; t += 3) { const Vertex &a = M.v[M.i[t]], &b = M.v[M.i[t + 1]], &d = M.v[M.i[t + 2]]; const int w = kind(a.mat); if (!w) continue;
          const float ex = b.pos.x - a.pos.x, ez = b.pos.z - a.pos.z, fx = d.pos.x - a.pos.x, fz = d.pos.z - a.pos.z, area = ex * fz - ez * fx; if (fabsf(area) < 1e-4f) continue; const float ey = b.pos.y - a.pos.y, fy = d.pos.y - a.pos.y, steep = std::max(fabsf(ey * fz - ez * fy), fabsf(ey * fx - ex * fy)); if (steep > 4 * fabsf(area)) continue; // walls are not ground
          auto [xa, xb] = std::minmax({a.pos.x, b.pos.x, d.pos.x}); auto [za, zb] = std::minmax({a.pos.z, b.pos.z, d.pos.z}); const int i0 = std::max(0, int(ceilf((xa - WORLD_MIN_X) / CELL - .5f))), i1 = std::min(W - 1, int(floorf((xb - WORLD_MIN_X) / CELL - .5f))), j0 = std::max(r0, int(ceilf((za - WORLD_MIN_Z) / CELL - .5f))), j1 = std::min(r1 - 1, int(floorf((zb - WORLD_MIN_Z) / CELL - .5f)));
          for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) { const float px = WORLD_MIN_X + (float(i) + .5f) * CELL - a.pos.x, pz = WORLD_MIN_Z + (float(j) + .5f) * CELL - a.pos.z, u = (px * fz - pz * fx) / area, v = (ex * pz - ez * px) / area; if (u < -1e-4f || v < -1e-4f || u + v > 1.0002f) continue; const float y = a.pos.y + u * ey + v * fy; const size_t o = size_t(j) * W + size_t(i);
            if (w == 1) { if (y > land[o]) { land[o] = y; cover[o] = t; } } else { if (y < low[o]) { low[o] = y; road[o] = t; } high[o] = std::max(high[o], y); } } } } });
    fine.assign(N, NONE); std::vector<float> over(N, NONE); // the ground is the open land, or the road that lies on it; without land it is the lowest road
    for (size_t o = 0; o < N; o++) { const bool any = high[o] > NONE; float g = land[o]; if (any) { if (g == NONE || fabsf(low[o] - g) < APART) { g = low[o]; cover[o] = road[o]; } else if (fabsf(high[o] - g) < APART) g = high[o]; if (low[o] < g - APART) over[o] = low[o]; else if (high[o] > g + APART) over[o] = high[o]; } fine[o] = g; }
    auto spread = [&](long step, size_t from, size_t count) { float last = NONE; for (size_t k = 0; k < count; k++, from += size_t(step)) { if (fine[from] > NONE) last = fine[from]; else if (last > NONE) fine[from] = last; } }; // under buildings nothing was found: carry on what lies beside them
    parallel(size_t(H), [&](size_t j) { spread(1, j * W, W); spread(-1, j * W + W - 1, W); }); parallel(size_t(W), [&](size_t i) { spread(W, i, H); spread(-W, i + size_t(H - 1) * W, H); }); for (float& y : fine) if (y == NONE) y = 0;
    const size_t C = size_t(PROBE_X) * PROBE_Z; ground.resize(C); deck.assign(C, NONE);
    for (int z = 0; z < PROBE_Z; z++) for (int x = 0; x < PROBE_X; x++) { float g = 0, d = 0; int n = 0; for (int k = 0; k < SUB * SUB; k++) { size_t o = size_t(z * SUB + k / SUB) * W + size_t(x * SUB + k % SUB); g += fine[o] / (SUB * SUB); if (over[o] > NONE) { d += over[o]; n++; } } const size_t o = size_t(z) * PROBE_X + size_t(x); ground[o] = g; if (n) deck[o] = d / float(n); }
    for (int pass = 0; pass < 2; pass++) { auto was = deck; for (int z = 0; z < PROBE_Z; z++) for (int x = 0; x < PROBE_X; x++) { if (was[size_t(z) * PROBE_X + size_t(x)] > NONE) continue; float d = 0; int n = 0; for (int b = std::max(0, z - 1); b <= std::min(PROBE_Z - 1, z + 1); b++) for (int a = std::max(0, x - 1); a <= std::min(PROBE_X - 1, x + 1); a++) if (float q = was[size_t(b) * PROBE_X + size_t(a)]; q > NONE) { d += q; n++; } if (n) deck[size_t(z) * PROBE_X + size_t(x)] = d / float(n); } } // so that everything beside a road, too, stands between columns that know it
    for (size_t o = 0; o < C; o++) if (deck[o] == NONE) deck[o] = ground[o];
  }
  bool decked(size_t o) const { return fabsf(deck[o] - ground[o]) > .01f; }
};

// ---------------------------------------------------------------- the world from afar
// One index range per zone: the land on a 16 m grid, all roads, and whatever is at least a few metres large. Rays see it beyond the detailed zones, the camera beyond FAR_VIEW.
struct FarLand {
  static constexpr int GRID = 16; std::vector<Vertex> v; std::vector<uint32_t> i, first, count; // indices from `base` on are vertices in here, smaller ones in the world mesh
  FarLand(const Scene& S, const Heights& h, uint32_t base) {
    const size_t nz = S.zones.size(); std::vector<std::vector<Vertex>> V(nz); std::vector<std::vector<uint32_t>> I(nz); const int N = int(Zone::SIZE) / GRID, STEP = GRID / int(Heights::CELL); const uint32_t OWN = 1u << 31; auto& M = S.mesh;
    parallel(nz, [&](size_t k) { auto& q = S.zones[k]; const float ox = WORLD_MIN_X + float(q.x) * Zone::SIZE, oz = WORLD_MIN_Z + float(q.z) * Zone::SIZE; const bool land = q.x >= 0 && q.z >= 0 && ox < WORLD_MIN_X + WORLD_SIZE_X && oz < WORLD_MIN_Z + WORLD_SIZE_Z; auto& O = I[k];
      auto ground = [&](int x, int z) { return h.fine[size_t(std::clamp(z, 0, Heights::H - 1)) * Heights::W + size_t(std::clamp(x, 0, Heights::W - 1))]; };
      if (land) { const int bx = q.x * N * STEP, bz = q.z * N * STEP; for (int z = 0; z <= N; z++) for (int x = 0; x <= N; x++) { const int cx = bx + x * STEP, cz = bz + z * STEP; float y = 1e9f; uint32_t from = ~0u; for (int b = -2; b < 2; b++) for (int a = -2; a < 2; a++) { y = std::min(y, ground(cx + a * 2, cz + b * 2)); if (from == ~0u && cx + a >= 0 && cz + b >= 0 && cx + a < Heights::W && cz + b < Heights::H) from = h.cover[size_t(cz + b) * Heights::W + size_t(cx + a)]; } // a little low, so that it stays under the real thing
          Vertex p{}; const f3 n = norm(V3(ground(cx - 4, cz) - ground(cx + 4, cz), 8 * Heights::CELL, ground(cx, cz - 4) - ground(cx, cz + 4))); const float X = std::min(ox + float(x * GRID), WORLD_MIN_X + WORLD_SIZE_X), Z = std::min(oz + float(z * GRID), WORLD_MIN_Z + WORLD_SIZE_Z); p.pos = {X, y - .4f, Z}; p.normal = packNormal(n); p.uv = V2(X, Z); if (from != ~0u && (M.v[M.i[from]].mat & 255) != M_ROAD) { p.mat = M.v[M.i[from]].mat; p.color = M.v[M.i[from]].color; } else { p.mat = M_CONCRETE; p.color = rgba(.40f, .40f, .39f); } V[k].push_back(p); }
        for (int z = 0; z < N; z++) for (int x = 0; x < N; x++) { const uint32_t a = uint32_t(z * (N + 1) + x) | OWN, b = a + 1, c = a + uint32_t(N) + 1, d = c + 1; for (uint32_t t : {a, c, b, b, c, d}) O.push_back(t); } }
      for (uint32_t c = q.cluster; c < q.cluster + q.clusters; c++) { auto& u = S.clusters[c]; if (u.maxDist < 1e6f) continue; for (uint32_t t = u.first; t < u.first + u.count; t += 3) { auto at = [&](uint32_t e) { auto& p = M.v[M.i[t + e]].pos; return V3(p.x, p.y, p.z); }; const f3 a = at(0), e = at(1) - a, f = at(2) - a; const float edge = std::max({simd_length(e), simd_length(f), simd_length(e - f)}), thin = simd_length(simd_cross(e, f)) / std::max(edge, 1e-6f); const int w = Heights::kind(M.v[M.i[t]].mat);
          bool keep = w == 2 ? thin > 1 : edge > 5 && thin > 1.5f; if (keep && land && w == 1) { const f3 m = a + (e + f) / 3; keep = m.y > ground(int((m.x - WORLD_MIN_X) / Heights::CELL), int((m.z - WORLD_MIN_Z) / Heights::CELL)) + 12; } if (keep) for (uint32_t s = 0; s < 3; s++) O.push_back(M.i[t + s]); } } });
    for (size_t k = 0; k < nz; k++) { const uint32_t o = base + uint32_t(v.size()); first.push_back(uint32_t(i.size())); count.push_back(uint32_t(I[k].size())); for (uint32_t t : I[k]) i.push_back(t & OWN ? (t & ~OWN) + o : t); v.insert(v.end(), V[k].begin(), V[k].end()); }
  }
};

// ---------------------------------------------------------------- fingerprint
inline uint64_t fold(const void* p, size_t n, uint64_t seed) { // any changed bit changes the result; whole buffers are read in parallel pieces
  const size_t PIECE = 4 << 20, m = n / PIECE + 1; std::vector<uint64_t> part(m); parallel(m, [&](size_t k) { const uint8_t *b = (const uint8_t*)p + k * PIECE, *e = std::min(b + PIECE, (const uint8_t*)p + n); uint64_t h[4] = {k + 1, k + 2, k + 3, k + 4}; for (; b + 32 <= e; b += 32) { uint64_t w[4]; memcpy(w, b, 32); for (int q = 0; q < 4; q++) { h[q] = (h[q] ^ w[q]) * 0x9E3779B97F4A7C15ull; h[q] ^= h[q] >> 29; } } uint64_t t = 0; for (; b < e; b++) t = t * 257 + *b + 1; for (uint64_t q : h) t = (t ^ q) * 0xD6E8FEB86659FD93ull, t ^= t >> 32; part[k] = t; });
  for (uint64_t h : part) seed = (seed ^ h) * 0x9E3779B97F4A7C15ull, seed ^= seed >> 31; return seed ^ n; }

#if !defined NS_PORTABLE || defined _WIN32
// ---------------------------------------------------------------- the file with baked light
#ifdef _WIN32
extern "C" { // Windows' own compression, cabinet.dll; 5 is LZMS, the densest
__declspec(dllimport) int __stdcall CreateCompressor(unsigned long, void*, void**); __declspec(dllimport) int __stdcall Compress(void*, const void*, size_t, void*, size_t, size_t*); __declspec(dllimport) int __stdcall CloseCompressor(void*);
__declspec(dllimport) int __stdcall CreateDecompressor(unsigned long, void*, void**); __declspec(dllimport) int __stdcall Decompress(void*, const void*, size_t, void*, size_t, size_t*); __declspec(dllimport) int __stdcall CloseDecompressor(void*); }
#endif
// Header, table of blocks, then compressed pieces: the coarse grid, the map picture and one piece for each block that has fine probes.
struct BakeFile {
  static constexpr uint32_t MAGIC = 0x314c534e, VERSION = 1; // VERSION: raise it whenever probes are placed, traced or stored differently
  static constexpr int BX = PROBE_X / PROBE_BLOCK, BZ = PROBE_Z / PROBE_BLOCK; static constexpr size_t PROBES = PROBE_BLOCK * PROBE_BLOCK * PROBE_Y, SIZE = 17; // probes in a block, bytes per probe
  struct Piece { uint64_t at; uint32_t bytes, whole; }; struct Header { uint32_t magic, version; uint64_t world; Piece coarse, map; uint32_t mapW, mapH; };
#ifdef NS_PORTABLE
  using Bytes = std::vector<uint8_t>;
#else
  using Bytes = NSData*;
#endif
  Bytes data; Header head{}; const Piece* table = nullptr;
  using half4 = simd_half4; // light is kept as four planes of these: red, green, blue, open sky
  static uint32_t rgb9(float r, float g, float b) { float m = std::max({r, g, b, 0.f}); if (m < 1e-6f) return 0; int e = std::max(-15, int(floorf(log2f(m))) + 1); float s = exp2f(float(9 - e)); if (int(m * s + .5f) > 511) { e++; s /= 2; } e = std::min(e, 16); auto q = [&](float v) { return uint32_t(clampf(v * s + .5f, 0, 511)); }; return q(r) | q(g) << 9 | q(b) << 18 | uint32_t(e + 15) << 27; }
  static void pack(const half4* in, uint8_t* out) { // one plane per byte: planes compress far better than probes
    for (size_t k = 0; k < PROBES; k++) { uint8_t b[SIZE]; auto at = [&](size_t c) -> const half4& { return in[c * PROBES + k]; }; const float r = at(0).x, g = at(1).x, l = at(2).x, o = clampf(float(at(3).x) / 1.25f, 0, 1); uint32_t e = rgb9(r, g, l); memcpy(b, &e, 4); f3 base = unrgb9(e); auto s8 = [](float v, float top) { return uint8_t(int8_t(lrintf(top > 1e-7f ? clampf(v / top, -1, 1) * 127 : 0))); }; for (int c = 0; c < 3; c++) for (int a = 0; a < 3; a++) b[4 + c * 3 + a] = s8(at(size_t(c))[a + 1], base[c] * 2); b[13] = uint8_t(lrintf(o * 255)); for (int a = 0; a < 3; a++) b[14 + a] = s8(at(3)[a + 1], float(b[13]) / 255 * 2.5f); for (size_t q = 0; q < SIZE; q++) out[q * PROBES + k] = b[q]; } }
  static f3 unrgb9(uint32_t e) { float s = exp2f(float(int(e >> 27) - 15 - 9)); return V3(float(e & 511), float(e >> 9 & 511), float(e >> 18 & 511)) * s; }
  static void unpack(const uint8_t* in, half4* out) {
    for (size_t k = 0; k < PROBES; k++) { uint32_t e = uint32_t(in[k]) | uint32_t(in[PROBES + k]) << 8 | uint32_t(in[2 * PROBES + k]) << 16 | uint32_t(in[3 * PROBES + k]) << 24; const f3 l = unrgb9(e); auto s8 = [&](size_t q) { return float(int8_t(in[q * PROBES + k])) / 127; }; for (size_t c = 0; c < 3; c++) out[c * PROBES + k] = simd_half(simd_make_float4(1, s8(4 + c * 3) * 2, s8(5 + c * 3) * 2, s8(6 + c * 3) * 2) * l[int(c)]); const float o = float(in[13 * PROBES + k]) / 255 * 1.25f; out[3 * PROBES + k] = simd_half(simd_make_float4(1, s8(14) * 2, s8(15) * 2, s8(16) * 2) * o); } }
  bool has(int bx, int bz) const { return table && table[bz * BX + bx].bytes; }
#ifdef NS_PORTABLE
  static size_t length(const Bytes& b) { return b.size(); } static const void* start(const Bytes& b) { return b.data(); }
  static Bytes squeeze(const void* p, size_t n) { void* h = nullptr; Bytes o(n + 65536); size_t k = 0; if (!CreateCompressor(5, nullptr, &h) || !Compress(h, p, n, o.data(), o.size(), &k)) k = 0; if (h) CloseCompressor(h); o.resize(k); return o; }
  Bytes piece(const Piece& p) const { if (!p.bytes || p.at > data.size() || p.bytes > data.size() - p.at) return {}; static thread_local struct Undo { void* h = nullptr; ~Undo() { if (h) CloseDecompressor(h); } } u; void*& h = u.h; Bytes o(p.whole); size_t k = 0; if ((!h && !CreateDecompressor(5, nullptr, &h)) || !Decompress(h, data.data() + p.at, p.bytes, o.data(), o.size(), &k) || k != p.whole) return {}; return o; }
  static std::unique_ptr<BakeFile> open(const std::string& path, uint64_t world) {
    FILE* f = fopen(path.c_str(), "rb"); if (!f) return nullptr; auto o = std::make_unique<BakeFile>(); fseek(f, 0, SEEK_END); o->data.resize(size_t(std::max(0l, ftell(f)))); fseek(f, 0, SEEK_SET); const bool ok = fread(o->data.data(), 1, o->data.size(), f) == o->data.size(); fclose(f); if (!ok || o->data.size() < sizeof(Header) + size_t(BX) * BZ * sizeof(Piece)) return nullptr;
    memcpy(&o->head, o->data.data(), sizeof(Header)); if (o->head.magic != MAGIC || o->head.version != VERSION || o->head.world != world) return nullptr; o->table = (const Piece*)(o->data.data() + sizeof(Header)); return o; }
#else
  static size_t length(NSData* b) { return b.length; } static const void* start(NSData* b) { return b.bytes; }
  static NSData* squeeze(const void* p, size_t n) { return [[NSData dataWithBytesNoCopy:(void*)p length:n freeWhenDone:NO] compressedDataUsingAlgorithm:NSDataCompressionAlgorithmLZFSE error:nil]; }
  NSData* piece(const Piece& p) const { if (!p.bytes || p.at + p.bytes > data.length) return nil; NSData* d = [[data subdataWithRange:NSMakeRange(p.at, p.bytes)] decompressedDataUsingAlgorithm:NSDataCompressionAlgorithmLZFSE error:nil]; return d.length == p.whole ? d : nil; }
  static std::unique_ptr<BakeFile> open(NSString* dir, uint64_t world) { // the file in this folder that belongs to this world, if there is one
    for (NSString* n in [NSFileManager.defaultManager contentsOfDirectoryAtPath:dir error:nil]) { if (![n.pathExtension isEqualToString:@"nsl"]) continue; auto f = std::make_unique<BakeFile>(); f->data = [NSData dataWithContentsOfFile:[dir stringByAppendingPathComponent:n] options:NSDataReadingMappedAlways error:nil]; const size_t least = sizeof(Header) + size_t(BX) * BZ * sizeof(Piece); if (f->data.length < least) continue; memcpy(&f->head, f->data.bytes, sizeof(Header)); if (f->head.magic != MAGIC || f->head.version != VERSION || f->head.world != world) continue; f->table = (const Piece*)((const uint8_t*)f->data.bytes + sizeof(Header)); return f; }
    return nullptr; }
#endif
  // blocks: packed probes of every block, empty where there are none
  static bool write(const std::string& path, uint64_t world, const std::vector<half4>& coarse, const std::vector<uint8_t>& map, uint32_t mapW, uint32_t mapH, const std::vector<std::vector<uint8_t>>& blocks) {
    Header h{MAGIC, VERSION, world, {}, {}, mapW, mapH}; std::vector<Piece> t(size_t(BX) * BZ); uint64_t at = sizeof(Header) + t.size() * sizeof(Piece); std::vector<Bytes> z(blocks.size()); parallel(blocks.size(), [&](size_t k) { if (!blocks[k].empty()) z[k] = squeeze(blocks[k].data(), blocks[k].size()); }); Bytes c = squeeze(coarse.data(), coarse.size() * sizeof(half4)), m = squeeze(map.data(), map.size()); auto put = [&](const Bytes& d, size_t whole) { Piece p{at, uint32_t(length(d)), uint32_t(whole)}; at += length(d); return p; };
    h.coarse = put(c, coarse.size() * sizeof(half4)); h.map = put(m, map.size()); for (size_t k = 0; k < z.size(); k++) if (length(z[k])) t[k] = put(z[k], blocks[k].size()); FILE* f = fopen(path.c_str(), "wb"); if (!f) return false; auto w = [&](const void* p, size_t n) { return fwrite(p, 1, n, f) == n; }; bool ok = w(&h, sizeof h) && w(t.data(), t.size() * sizeof(Piece)) && w(start(c), length(c)) && w(start(m), length(m)); for (auto& d : z) if (length(d)) ok = ok && w(start(d), length(d)); return !fclose(f) && ok; }
};
#endif
