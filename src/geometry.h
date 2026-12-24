#pragma once
#include "shared.h"
#include <vector>
#include <cmath>
#include <functional>
#include <algorithm>
using f2 = simd_float2; using f3 = simd_float3; using f4 = simd_float4; using m4 = simd_float4x4;
constexpr float PI = 3.14159265f;
inline float clampf(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
inline float lerpf(float a, float b, float t) { return a + (b - a) * t; }
inline float smooth01(float a, float b, float x) { float t = clampf((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
inline f3 V3(float x, float y, float z) { return simd_make_float3(x, y, z); }
inline f2 V2(float x, float y) { return simd_make_float2(x, y); }
inline f3 norm(f3 v) { float l = simd_length(v); return l > 1e-8f ? v / l : V3(0, 1, 0); }

struct Rng {
  uint64_t s; explicit Rng(uint64_t seed) : s(seed * 0x9E3779B97F4A7C15ull + 0x1234567) {}
  uint32_t u() { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return uint32_t(s >> 32); }
  float f() { return (u() & 0xffffff) / 16777216.0f; }
  float r(float a, float b) { return a + (b - a) * f(); }
  int i(int a, int b) { return a + int(u() % uint32_t(b - a + 1)); }
  bool p(float c) { return f() < c; }
};

uint32_t packNormal(f3 n); f3 unpackNormal(uint32_t n);
uint32_t rgba(float r, float g, float b, float a = 1);
inline uint32_t rgba(f3 c, float a = 1) { return rgba(c.x, c.y, c.z, a); }

// Object frame: right/up/fwd axes with an origin. All builder helpers take one.
struct Xf {
  f3 o{0, 0, 0}, x{1, 0, 0}, y{0, 1, 0}, z{0, 0, 1};
  f3 pt(float a, float b, float c) const { return o + x * a + y * b + z * c; }
  f3 dir(f3 d) const { return x * d.x + y * d.y + z * d.z; }
  Xf at(float a, float b, float c) const { Xf r = *this; r.o = pt(a, b, c); return r; }
  Xf rotY(float a) const { Xf r = *this; float c = cosf(a), s = sinf(a); r.x = x * c - z * s; r.z = x * s + z * c; return r; }
};
struct Mesh; void lampPost(Mesh& m, const Xf& t, float reach, float h, f3 col, int lod); // a street lamp that leans over the road along z
Xf frameFrom(f3 o, f3 dirZ);   // z axis = dirZ projected on the ground

struct Mesh {
  std::vector<Vertex> v; std::vector<uint32_t> i; std::vector<uint8_t> cls; // cls: per triangle detail class
  uint32_t mat = 0, col = 0xffffffff; uint8_t curCls = 0;
  void set(uint32_t m, uint32_t param = 0, uint32_t c = 0xffffffff) { mat = m | (param << 8); col = c; }
  uint32_t vert(f3 p, f3 n, f2 uv);
  void tri(uint32_t a, uint32_t b, uint32_t c) { i.push_back(a); i.push_back(b); i.push_back(c); cls.push_back(curCls); }
  // corners counter-clockwise seen from the front; uv given by size in metres (or atlas rect)
  void quad(f3 a, f3 b, f3 c, f3 d, f2 ua, f2 ub, f2 uc, f2 ud);
  void quad(f3 a, f3 b, f3 c, f3 d);                       // uv in metres
  void box(const Xf& t, f3 c, f3 h, int skipMask = 0);     // centre, half extents; mask bits: -x +x -y +y -z +z
  void boxM(const Xf& t, f3 c, f3 h, uint32_t sideMat, uint32_t topMat, uint32_t param, uint32_t color);
  void cyl(f3 a, f3 b, float ra, float rb, int n, bool caps = true);
  void tube(const std::vector<f3>& pts, float r, int n);
  void sphere(f3 c, f3 r, int n);
  void lathe(const Xf& t, const std::vector<f2>& prof, int n, const std::function<void(int)>& matFor = nullptr); // around x axis, prof=(x,r)
  void append(const Mesh& m, const Xf& t);
};
// Dual surface-nets isosurface extraction. sdf(p)<0 inside. mirrored across x=0 when lo.x==0.
Mesh meshSdf(const std::function<float(f3)>& sdf, f3 lo, f3 hi, float cell, bool mirrorX);
