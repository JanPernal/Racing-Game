#pragma once
#include "geometry.h"
#include <string>
// Playable area. The light, rain-cover and collision grids all cover this square.
constexpr float LAND_X0 = -3584, LAND_X1 = 3584, LAND_Z0 = -3584, LAND_Z1 = 3584, WATER_Y = -2.6f, LAKE_Y = 9;
enum Biome : uint8_t { B_CITY, B_MODERN, B_SUBURB, B_COAST, B_NATURE, B_TRAD, B_HILLS, B_ALPS, B_SEA, B_LAKE }; // the regions of the map, as tools/world/biome.py numbers them

struct TrackSample { float tilt = 0; /* how much the surface rises per metre to the right */ f3 p, t, r; float s, k, hw; bool elevated, tunnel; bool rail[2]; uint8_t zone = B_SUBURB; bool guard[2] = {false, false}; float walk = 0; };  // k: signed curvature (+ = right); rail[0] left, [1] right; guard: a barrier there never gives way; walk: width of the pavement
struct Gap { float s, half; int side; };  // opening in the kerb and barriers for a junction; side 0 = both
enum RoadKind : uint8_t { AUTOBAHN, HIGHWAY, MAIN, SMALL, RAMP, RING, RAIL, RIVER };
struct RoadEnd { enum Type : int { NONE, TEE, BUTT, MERGE, LEAD, DEAD, STOP, OPEN }; int type = NONE, host = -1; float s = 0; bool wedge = false; float out[17] = {}, top[17] = {}; }; // wedge: where the other road's edge runs at an angle or in a curve, the gap up to it is paved: how far past the end it reaches at 17 points from left to right, and its height there. What the first and last sample join: at length s of track `host`
struct Track {
  std::vector<TrackSample> a; float length = 0; bool closed = true; RoadKind kind = MAIN; std::string name; std::vector<Gap> gaps; bool oneway = false, dirt = false, quiet = false; int bowl = 0, twin = -1; RoadEnd end[2]; // quiet: made for driving, without traffic or houses; bowl: the speedway, banked and walled, 1 or -1 where its outside lies to the right or left; twin: the other carriageway; one-way roads run in the direction of their samples; dirt: an unpaved path, two wheel tracks in the grass
  static constexpr float CURB = 0.14f;
  void build(const std::vector<f3>& cp, bool loop, float halfWidth, int smooth);
  bool fast() const { return kind == AUTOBAHN || kind == HIGHWAY; } bool street() const { return kind == MAIN || kind == SMALL || kind == RING; } bool drivable() const { return kind < RAIL; }
  int wrap(int i) const { int n = int(a.size()); return closed ? ((i % n) + n) % n : std::clamp(i, 0, n - 1); }
  const TrackSample& at(int i) const { return a[size_t(wrap(i))]; }
  int segments() const { return int(a.size()) - (closed ? 0 : 1); }
  struct Hit { int i = 0; float s = 0, d = 0; f3 p, t, r; float hw = 0; bool elevated = false, tunnel = false; float walk = 0; };  // d: signed lateral, + = right
  Hit nearest(float x, float z, int hint = -1, int window = 14) const;
  Hit sample(float s) const;
  float railOffset(const TrackSample& q) const { return bowl ? .4f : q.tunnel ? .75f : q.elevated ? 0.f : fast() ? .55f : .75f; } // from the road edge to the face of the barrier
  float railAt(int i) const { float o = 0; for (int k = -7; k <= 7; k++) o += railOffset(at(i + k)); return o / 15; } // eased, so the barrier line never has a step
  float railHeight(const TrackSample& q) const { return bowl ? 1.3f : q.tunnel ? 6.f : q.elevated ? 1.75f : .9f; }
  bool nearGap(float s, float margin, int side = 0) const;
  float shoulder() const { return fast() ? 1.5f : kind == RAMP ? 1.4f : 1.2f; } float side(const TrackSample& q) const { return std::max(shoulder(), q.walk); } // width of what lies beside the asphalt
  static constexpr float APRON = 7; float reach(float walk) const { return bowl ? APRON : walk > 0 ? std::max(walk, .3f) + 3.2f : shoulder() + 2.2f; } // how far from the asphalt the ground belongs to the road
  float beside(float e, float walk, float kerb = 1, float* slope = nullptr) const { // height of that ground against the asphalt, e metres from its edge. World::road() draws the same line: change both
    if (bowl) { if (slope) *slope = 0; return lerpf(-.02f, -.12f, clampf(e - APRON + 1, 0, 1)); } // the level apron inside the speedway
    const float w = std::max(walk, .3f), K = CURB * kerb * smooth01(.3f, 1.f, walk), g = kind == SMALL ? .3f : .5f, sh = shoulder(); const float x[4] = {walk > 0 ? .2f : g, walk > 0 ? w : g + .01f, walk > 0 ? w + 1.6f : sh + .6f, reach(walk)}, y[4] = {walk > 0 ? K : -.01f, walk > 0 ? K : -.01f, walk > 0 ? -.25f : -.26f, -.85f};
    if (slope) *slope = 0; if (e < x[0]) return y[0] * smooth01(0, x[0], e); for (int i = 0; i < 3; i++) if (e < x[i + 1]) { const float m = (y[i + 1] - y[i]) / std::max(x[i + 1] - x[i], .01f); if (slope) *slope = i ? m : 0; return y[i] + m * (e - x[i]); } return y[3]; }
  float kerb(float s, int side) const { float k = 1; for (auto& g : gaps) { if (g.side && side != g.side) continue; float d = fabsf(s - g.s); if (closed) d = std::min(d, length - d); k = std::min(k, smooth01(0, 1.5f, d - g.half)); } return k; } // 0 where it is lowered for a junction
  void finish();
};
// Height field on a 4 m grid, split into the same triangles that are drawn.
struct Terrain {
  static constexpr float C = 4; static constexpr int W = int((LAND_X1 - LAND_X0) / C) + 1, H = int((LAND_Z1 - LAND_Z0) / C) + 1, TILE = 16;
  std::vector<float> h, edge; std::vector<uint8_t> step;  // step: grid spacing used to draw each tile, 0 = nothing to draw
  std::vector<uint8_t> zone; static constexpr int ZW = 449; Biome biome(float x, float z) const { int i = std::clamp(int((x - LAND_X0) / 16 + .5f), 0, ZW - 1), j = std::clamp(int((z - LAND_Z0) / 16 + .5f), 0, ZW - 1); return Biome(zone[size_t(j * ZW + i)]); }
  bool lakeSheet(int i, int j) const { bool w = false; for (int a = -1; a <= 3; a++) for (int b = -1; b <= 3; b++) w |= zone[size_t(std::clamp(j + b, 0, ZW - 1) * ZW + std::clamp(i + a, 0, ZW - 1))] == B_LAKE; return w; } // whether the lake is drawn in the 32 m square that starts at this point of the zone grid
  float at(float x, float z, f3* n = nullptr) const;
  float roadEdge(float x, float z) const;           // metres to the edge of the nearest road above ground, up to about 80; quick lookup for placing things
  float& v(int x, int z) { return h[size_t(z) * W + size_t(x)]; } float v(int x, int z) const { return h[size_t(z) * W + size_t(x)]; }
};
struct Paved { f2 c, ax, h; float y; f3 g{0, 0, 0}; bool deck = false, pit = false; float r = 0; float at(f2 l) const { return y + g.x * l.x + g.y * l.y + g.z * l.x * l.y; }
  bool holds(float x, float z, f2& l) const { const f2 d = V2(x, z) - c; const float far = r > 0 ? r + h.y : h.x + h.y; if (fabsf(d.x) > far || fabsf(d.y) > far) return false; l = V2(simd_dot(d, ax), simd_dot(d, V2(-ax.y, ax.x))); if (r > 0) l = V2(atan2f(l.y, l.x), simd_length(d) - r); return fabsf(l.x) <= h.x + (r > 0 ? .01f / r : .01f) && fabsf(l.y) <= h.y + .01f; } }; /* a centimetre over, so that no wheel finds the seam between two pieces */ // r: a piece of a ring of that middle radius, ax towards its middle; x is then the angle from there and y the way outwards. Else // hard ground beside the roads: centre, direction of its x axis, half sizes, height, and how that changes along x, z and both. deck: a floor of a garage, with others over or under it; pit: its lowest one below the ground, the land does not count above it
struct Net {
  std::vector<Paved> paved;
  std::vector<Track> r; Terrain ter; std::vector<f3> crossings; // crossings: where a railway meets a road on the level
  bool load(const std::string& file); // assets/map/map.bin, written by tools/world/mapfile.py
  int find(const char* name, int part = 0) const; // index of the part-th road called so, or -1
  // Height, normal and surface under (x,z) for something at height y.
  float ground(float x, float z, float y, f3* n = nullptr, bool* onRoad = nullptr, int* road = nullptr) const;
  float ceiling(float x, float z, float y) const; // underside of the lowest garage floor above a point, 1e9 in the open
  struct Near { int road = -1; Track::Hit h; float dist = 1e9f; };
  Near nearest(float x, float z, float y = -1e9f, bool rails = false) const;  // closest road of all, any distance; rails: railways and rivers count too
  bool wedge(const Track& t, int e, float x, float z, float m, float& y) const; // whether a point lies on the paved wedge at an end of a street, and its height there
  int covers(float x, float z, float y, int self = -1, float margin = 0, bool rails = false) const; // road (other than self) whose asphalt lies here, or -1; rails: railways instead
  void index();  // rebuild the lookup grids after changing r
  float clearance(float x, float z) const { return nearest(x, z).dist; }
 private:
  struct Ref { uint16_t road; uint16_t i; }; std::vector<uint32_t> start, far; std::vector<Ref> refs, farRefs;
  static constexpr float GC = 8, FC = 64; static constexpr int GW = int((LAND_X1 - LAND_X0) / GC) + 1, GH = int((LAND_Z1 - LAND_Z0) / GC) + 1, FW = int((LAND_X1 - LAND_X0) / FC) + 1;
};
