// The part of Apple's <simd/simd.h> that the game uses, for every other platform. Needs clang (on Windows: clang-cl),
// whose vector extension gives the same sizes, alignment and swizzles. Build with -DNS_PORTABLE=ON to test it on a Mac.
#pragma once
#include <cmath>
typedef float vector_float2 __attribute__((ext_vector_type(2))); typedef float vector_float3 __attribute__((ext_vector_type(3))); typedef float vector_float4 __attribute__((ext_vector_type(4)));
typedef unsigned int vector_uint4 __attribute__((ext_vector_type(4)));
typedef vector_float2 simd_float2; typedef vector_float3 simd_float3; typedef vector_float4 simd_float4;
struct simd_float3x3 { simd_float3 columns[3]; };
struct matrix_float4x4 { simd_float4 columns[4]; }; typedef matrix_float4x4 simd_float4x4;
struct simd_quatf { simd_float4 vector; }; // x y z = axis part, w = real part
inline simd_float2 simd_make_float2(float x, float y) { simd_float2 r; r.x = x; r.y = y; return r; }
inline simd_float3 simd_make_float3(float x, float y, float z) { simd_float3 r; r.x = x; r.y = y; r.z = z; return r; }
inline simd_float4 simd_make_float4(float x, float y, float z, float w) { simd_float4 r; r.x = x; r.y = y; r.z = z; r.w = w; return r; }
inline simd_float4 simd_make_float4(simd_float3 v, float w) { return simd_make_float4(v.x, v.y, v.z, w); }
inline float simd_dot(simd_float2 a, simd_float2 b) { return a.x * b.x + a.y * b.y; }
inline float simd_dot(simd_float3 a, simd_float3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline float simd_dot(simd_float4 a, simd_float4 b) { return a.x * b.x + a.y * b.y + a.z * b.z + a.w * b.w; }
template <class V> inline float simd_length(V v) { return sqrtf(simd_dot(v, v)); }
template <class V> inline float simd_distance(V a, V b) { return simd_length(a - b); }
template <class V> inline V simd_normalize(V v) { return v / simd_length(v); }
inline simd_quatf simd_normalize(simd_quatf q) { return {simd_normalize(q.vector)}; }
inline simd_float3 simd_cross(simd_float3 a, simd_float3 b) { return a.yzx * b.zxy - a.zxy * b.yzx; }
inline simd_float2 simd_min(simd_float2 a, simd_float2 b) { return simd_make_float2(fminf(a.x, b.x), fminf(a.y, b.y)); }
inline simd_float3 simd_min(simd_float3 a, simd_float3 b) { return simd_make_float3(fminf(a.x, b.x), fminf(a.y, b.y), fminf(a.z, b.z)); }
inline simd_float2 simd_clamp(simd_float2 v, simd_float2 lo, simd_float2 hi) { return simd_make_float2(fminf(fmaxf(v.x, lo.x), hi.x), fminf(fmaxf(v.y, lo.y), hi.y)); }
inline simd_float2 simd_max(simd_float2 a, simd_float2 b) { return simd_make_float2(fmaxf(a.x, b.x), fmaxf(a.y, b.y)); }
inline simd_float3 simd_max(simd_float3 a, simd_float3 b) { return simd_make_float3(fmaxf(a.x, b.x), fmaxf(a.y, b.y), fmaxf(a.z, b.z)); }
inline simd_float3 simd_abs(simd_float3 a) { return simd_max(a, -a); }
inline simd_float2 simd_abs(simd_float2 a) { return simd_max(a, -a); }
template <class V> inline V simd_mix(V a, V b, V t) { return a + (b - a) * t; }
inline simd_float3x3 simd_matrix(simd_float3 a, simd_float3 b, simd_float3 c) { return {{a, b, c}}; }
inline simd_float4x4 simd_matrix(simd_float4 a, simd_float4 b, simd_float4 c, simd_float4 d) { return {{a, b, c, d}}; }
inline simd_quatf simd_quaternion(float angle, simd_float3 axis) { return {simd_make_float4(axis * sinf(angle * .5f), cosf(angle * .5f))}; }
inline simd_quatf simd_quaternion(simd_float3x3 m) {
  const simd_float3 &a = m.columns[0], &b = m.columns[1], &c = m.columns[2]; float t = a.x + b.y + c.z, s; simd_float4 q;
  if (t > 0) { s = 2 * sqrtf(1 + t); q = simd_make_float4((b.z - c.y) / s, (c.x - a.z) / s, (a.y - b.x) / s, s / 4); }
  else if (a.x > b.y && a.x > c.z) { s = 2 * sqrtf(1 + a.x - b.y - c.z); q = simd_make_float4(s / 4, (a.y + b.x) / s, (c.x + a.z) / s, (b.z - c.y) / s); }
  else if (b.y > c.z) { s = 2 * sqrtf(1 + b.y - a.x - c.z); q = simd_make_float4((a.y + b.x) / s, s / 4, (b.z + c.y) / s, (c.x - a.z) / s); }
  else { s = 2 * sqrtf(1 + c.z - a.x - b.y); q = simd_make_float4((c.x + a.z) / s, (b.z + c.y) / s, s / 4, (a.y - b.x) / s); }
  return {q}; }
inline simd_quatf simd_slerp(simd_quatf a, simd_quatf b, float t) { float d = simd_dot(a.vector, b.vector); simd_float4 e = d < 0 ? -b.vector : b.vector; d = fabsf(d); if (d > .9995f) return simd_normalize(simd_quatf{a.vector * (1 - t) + e * t}); float w = acosf(d), s = sinf(w); return {a.vector * (sinf((1 - t) * w) / s) + e * (sinf(t * w) / s)}; }
inline simd_quatf simd_inverse(simd_quatf q) { return {simd_make_float4(-q.vector.xyz, q.vector.w) / simd_dot(q.vector, q.vector)}; }
inline simd_quatf simd_mul(simd_quatf p, simd_quatf q) { simd_float3 a = p.vector.xyz, b = q.vector.xyz; float s = p.vector.w, t = q.vector.w; return {simd_make_float4(b * s + a * t + simd_cross(a, b), s * t - simd_dot(a, b))}; }
inline simd_float3 simd_act(simd_quatf q, simd_float3 v) { simd_float3 u = q.vector.xyz, t = simd_cross(u, v) * 2; return v + t * q.vector.w + simd_cross(u, t); }
inline simd_float4 simd_mul(simd_float4x4 m, simd_float4 v) { return m.columns[0] * v.x + m.columns[1] * v.y + m.columns[2] * v.z + m.columns[3] * v.w; }
inline simd_float4x4 simd_mul(simd_float4x4 a, simd_float4x4 b) { return {{simd_mul(a, b.columns[0]), simd_mul(a, b.columns[1]), simd_mul(a, b.columns[2]), simd_mul(a, b.columns[3])}}; }
inline simd_float4x4 simd_matrix4x4(simd_quatf q) { return {{simd_make_float4(simd_act(q, simd_make_float3(1, 0, 0)), 0), simd_make_float4(simd_act(q, simd_make_float3(0, 1, 0)), 0), simd_make_float4(simd_act(q, simd_make_float3(0, 0, 1)), 0), simd_make_float4(0, 0, 0, 1)}}; }
